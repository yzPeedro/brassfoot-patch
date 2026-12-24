package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"testing"
	"testing/fstest"
)

func editedFixture(t *testing.T, seasonInstalled bool) (string, Manifest, map[string][]byte, func()) {
	t.Helper()
	stateDirBefore := stateDir
	stateDir = t.TempDir()
	game := t.TempDir()
	header := []byte{0xac, 0xed, 0, 5}
	write := func(path string, body []byte) {
		full := filepath.Join(game, filepath.FromSlash(path))
		if err := os.MkdirAll(filepath.Dir(full), 0700); err != nil {
			t.Fatal(err)
		}
		if err := os.WriteFile(full, body, 0600); err != nil {
			t.Fatal(err)
		}
	}
	write("options.bcf", []byte("x"))
	write(gameExecutablePath, []byte("MZ-original"))
	for n := 0; n < 12; n++ {
		write(fmt.Sprintf("teams/base%d.ban", n), append(append([]byte{}, header...), byte(n)))
	}
	body := func(text string) []byte { return append(append([]byte{}, header...), text...) }
	files := map[string][]byte{"cfgOriginal": body("cfg original"), "cfgPatch": body("cfg patch"), "newTeam": body("time novo"), "edited": body("editado pelo usuario")}
	fsys := fstest.MapFS{}
	recipeFor := func(path string, original, target []byte) {
		recipe := map[string]any{"schemaVersion": 1, "path": path, "originalSha256": digestBytes(original), "targetSha256": digestBytes(target),
			"originalSize": len(original), "targetSize": len(target), "operations": []map[string]any{{"add": target}}}
		encoded, _ := json.Marshal(recipe)
		fsys["bundled_release/patches/"+filepath.Base(path)+".json"] = &fstest.MapFile{Data: encoded}
	}
	recipeFor(nationalConfigPath, files["cfgOriginal"], files["cfgPatch"])
	recipeFor("teams/novo.ban", nil, files["newTeam"])
	exe := digestBytes([]byte("MZ-original"))
	variants := map[string]ComponentExecutable{}
	for _, name := range []string{variantOriginal, variantSeason, variantLive, variantFull} {
		variants[name] = ComponentExecutable{SHA256: exe, Size: 11}
		if !seasonInstalled && (name == variantSeason || name == variantFull) {
			variants[name] = ComponentExecutable{SHA256: digestBytes([]byte("MZ-temporada")), Size: 12}
		}
	}
	m := Manifest{SchemaVersion: 4, Kind: "BRASFOOT_RELEASE_PATCH", PatchSeason: patchYear(), Version: patchYearText + ".6.99", PublicationAllowed: true,
		Components: &ComponentConfig{Variants: variants},
		Files: []ManifestFile{
			{Operation: "replace", Path: nationalConfigPath, Size: int64(len(files["cfgPatch"])), SHA256: digestBytes(files["cfgPatch"]),
				AcceptedOriginalSHA256: []string{digestBytes(files["cfgOriginal"])}, VanillaSHA256: digestBytes(files["cfgOriginal"]),
				VanillaSize: int64(len(files["cfgOriginal"])), Component: componentSeason},
			{Operation: "add", Path: "teams/novo.ban", Size: int64(len(files["newTeam"])), SHA256: digestBytes(files["newTeam"]), VanillaMissing: true, Component: componentRosters},
		}}
	encoded, _ := json.Marshal(m)
	fsys["bundled_release/manifest.json"] = &fstest.MapFile{Data: encoded}
	previous := currentPayload()
	setPayload(fsys)
	write(nationalConfigPath, files["edited"])
	write("teams/novo.ban", files["edited"])
	return game, m, files, func() { stateDir = stateDirBefore; setPayload(previous) }
}

func TestEditedFilesAreBackedUpAndRebuilt(t *testing.T) {
	game, _, files, done := editedFixture(t, true)
	defer done()
	if err := keepOriginal(bytes.NewReader(files["cfgOriginal"]), digestBytes(files["cfgOriginal"])); err != nil {
		t.Fatal(err)
	}
	plan, err := stageTarget(t.TempDir(), game, TargetState{Rosters: true, Season: true})
	if err != nil {
		t.Fatal(err)
	}
	result, err := applyTarget(plan, InstallOptions{})
	if err != nil {
		t.Fatal(err)
	}
	for path, want := range map[string]string{nationalConfigPath: "cfgPatch", "teams/novo.ban": "newTeam"} {
		current, _ := os.ReadFile(filepath.Join(game, filepath.FromSlash(path)))
		saved, _ := os.ReadFile(filepath.Join(result.BackupPath, filepath.FromSlash(path)))
		if !bytes.Equal(current, files[want]) || !bytes.Equal(saved, files["edited"]) {
			t.Fatalf("%s: arquivo refeito ou backup incorreto", path)
		}
	}
}

func TestEditedFileWithoutStoredOriginalIsRefusedUntouched(t *testing.T) {
	game, _, files, done := editedFixture(t, true)
	defer done()
	_, err := stageTarget(t.TempDir(), game, TargetState{Rosters: true, Season: true})
	if d := diagnose(err); d.Code != "BF-104" {
		t.Fatalf("esperava BF-104: %v", err)
	}
	current, _ := os.ReadFile(filepath.Join(game, filepath.FromSlash(nationalConfigPath)))
	if !bytes.Equal(current, files["edited"]) {
		t.Fatal("arquivo do usuário mudou")
	}
}

func TestEditedFilesStayWhenComponentIsNotInstalled(t *testing.T) {
	game, _, _, done := editedFixture(t, false)
	defer done()
	plan, err := stageTarget(t.TempDir(), game, TargetState{Live: true})
	if err != nil || !plan.Empty {
		t.Fatalf("arquivos do usuário deveriam ficar como estão: %+v %v", plan, err)
	}
}

func TestEditedFilesAreRebuiltByTheFullPackagePath(t *testing.T) {
	game, _, files, done := editedFixture(t, true)
	defer done()
	if err := keepOriginal(bytes.NewReader(files["cfgOriginal"]), digestBytes(files["cfgOriginal"])); err != nil {
		t.Fatal(err)
	}
	staged := t.TempDir()
	if err := prepareBundledPayload(game, staged); err != nil {
		t.Fatal(err)
	}
	plan, err := inspect(staged, game)
	if err != nil {
		t.Fatal(err)
	}
	if _, err = install(plan, InstallOptions{}); err != nil {
		t.Fatal(err)
	}
	current, _ := os.ReadFile(filepath.Join(game, filepath.FromSlash(nationalConfigPath)))
	if !bytes.Equal(current, files["cfgPatch"]) {
		t.Fatal("BRA.cfg não foi refeito")
	}
}

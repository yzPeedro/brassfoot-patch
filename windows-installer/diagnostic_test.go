package main

import (
	"errors"
	"fmt"
	"strings"
	"testing"
)

func TestDiagnoseKnownCauses(t *testing.T) {
	cases := []struct {
		err  error
		code string
	}{
		{errors.New("O arquivo já está sendo usado por outro processo."), "BF-114"},
		{fmt.Errorf("falha de instalação; originais restaurados; backup em x: %w", errors.New("The process cannot access the file because it is being used by another process.")), "BF-114"},
		{fmt.Errorf("ERRO CRÍTICO: rollback incompleto; preserve backup x: %w", errors.New("sendo usado por outro processo")), "BF-109"},
		{errors.New("arquivo do Brasfoot ausente: teams/a.ban"), "BF-115"},
		{fmt.Errorf("executável do Brasfoot ausente: %w", errors.New("open bf22-23.exe")), "BF-115"},
		{errors.New("cópia original indisponível neste computador: bf22-23.exe"), "BF-116"},
		{errors.New("cópia original de teams/a.ban não confere"), "BF-116"},
		{errors.New("Windows não permitiu substituir o arquivo existente x: Acesso negado."), "BF-107"},
		{errors.New("algo novo"), "BF-199"},
	}
	for _, c := range cases {
		d := diagnose(c.err)
		if d.Code != c.code {
			t.Errorf("%q: esperado %s, recebido %s", c.err, c.code, d.Code)
		}
		if d.Detail != c.err.Error() {
			t.Errorf("%q: detalhe técnico perdido: %q", c.err, d.Detail)
		}
	}
}

func TestDiagnoseInUseAfterRollbackSaysOriginalsRestored(t *testing.T) {
	d := diagnose(fmt.Errorf("falha de instalação; originais restaurados; backup em x: %w", errors.New("being used by another process")))
	if !strings.Contains(d.Reason, "originais foram restaurados") {
		t.Fatalf("motivo não informa a restauração: %+v", d)
	}
}

func TestUnknownFailureDoesNotBlameSecurityCheck(t *testing.T) {
	d := diagnose(errors.New("algo novo"))
	if strings.Contains(d.Reason, "segurança") || !strings.Contains(d.Action, "Copiar detalhes") {
		t.Fatalf("mensagem genérica confusa: %+v", d)
	}
}

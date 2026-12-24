package main

import (
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"strings"
	"time"
)

// Diagnostic gives a clear cause and an action, rather than a raw filesystem error.
type Diagnostic struct {
	Code, Title, Reason, Action, Detail string
}

func (d Diagnostic) Full() string {
	return fmt.Sprintf("%s — %s\n\nO que aconteceu:\n%s\n\nComo resolver:\n%s\n\nDetalhes técnicos:\n%s", d.Code, d.Title, d.Reason, d.Action, d.Detail)
}

// Keep detailed errors available after closing the small installer window.
func diagnosticLogDir() string {
	root, err := backupRoot()
	if err != nil {
		return ""
	}
	return filepath.Join(filepath.Dir(root), "logs")
}

func recordDiagnostic(d Diagnostic) {
	logs := diagnosticLogDir()
	if logs == "" {
		return
	}
	if err := os.MkdirAll(logs, 0700); err != nil {
		return
	}
	file, err := os.OpenFile(filepath.Join(logs, "installer-"+time.Now().UTC().Format("2006-01-02")+".jsonl"), os.O_CREATE|os.O_APPEND|os.O_WRONLY, 0600)
	if err != nil {
		return
	}
	defer file.Close()
	_ = json.NewEncoder(file).Encode(map[string]any{
		"at": time.Now().UTC().Format(time.RFC3339), "product": productName,
		"version": productVersion, "hubVersion": hubVersion, "diagnostic": d,
	})
}

type UnknownOriginalError struct {
	Relative, Actual string
	Accepted         []string
}

func (e *UnknownOriginalError) Error() string {
	return fmt.Sprintf("arquivo original não reconhecido: %s (SHA-256 encontrado: %s)", e.Relative, e.Actual)
}

func diagnose(err error) Diagnostic {
	if err == nil {
		return Diagnostic{Code: "OK", Title: "Tudo pronto", Reason: "Verificações concluídas.", Action: "Você pode instalar o patch."}
	}
	raw := err.Error()
	var unknown *UnknownOriginalError
	if errors.As(err, &unknown) {
		expected := strings.Join(unknown.Accepted, "\n")
		return Diagnostic{"BF-104", "Arquivos do jogo diferentes da versão suportada",
			"O arquivo " + unknown.Relative + " não corresponde ao original esperado. Isso pode ocorrer se já existe outro patch, arquivos foram modificados ou o Brasfoot é de outra edição, e o hub não tem neste computador a cópia original para refazer o arquivo.",
			"Não apague arquivos nem force a instalação. Use uma instalação original compatível e tente novamente. Seus saves permanecem intactos.",
			"Arquivo: " + unknown.Relative + "\nSHA-256 encontrado: " + unknown.Actual + "\nSHA-256 aceitos: \n" + expected}
	}
	lower := strings.ToLower(raw)
	inUse := fileInUse(err) || strings.Contains(lower, "sendo usado por outro processo") || strings.Contains(lower, "being used by another process") || strings.Contains(lower, "bloqueou uma parte do arquivo") || strings.Contains(lower, "locked a portion of the file")
	if inUse && !strings.Contains(lower, "rollback incompleto") {
		reason := "Outro programa está usando um arquivo do Brasfoot. Costuma ser o próprio jogo (inclusive um Java que ficou aberto em segundo plano), o antivírus examinando a pasta ou a sincronização do OneDrive."
		if strings.Contains(lower, "originais restaurados") {
			reason += " A instalação foi desfeita e os arquivos originais foram restaurados."
		}
		return Diagnostic{"BF-114", "Um arquivo do jogo está em uso", reason, "Feche o Brasfoot e confira no Gerenciador de Tarefas se não sobrou nenhum Java aberto. Espere um minuto para o antivírus terminar a verificação e tente de novo. Se a pasta do jogo estiver no OneDrive, pause a sincronização durante a instalação.", raw}
	}
	switch {
	case strings.Contains(lower, "sem conexão") || strings.Contains(lower, "o github respondeu"):
		return Diagnostic{"BF-120", "Sem conexão com o GitHub", "O hub não conseguiu baixar a versão mais recente do patch.", "Confira a internet e tente de novo. Você ainda pode jogar e restaurar backups sem conexão.", raw}
	case strings.Contains(lower, "sha-256 publicado") || strings.Contains(lower, "não corresponde à versão publicada") || strings.Contains(lower, "não é uma release final"):
		return Diagnostic{"BF-121", "Download não conferiu", "O arquivo baixado não bate com a identificação publicada na release. Nada foi instalado.", "Tente de novo em alguns minutos. Se continuar, avise no GitHub do projeto.", raw}
	case strings.Contains(lower, "nenhuma versão do patch foi carregada") || strings.Contains(lower, "precisa do instalador"):
		return Diagnostic{"BF-122", "Versão do patch indisponível", "O hub ainda não tem uma versão do patch para instalar.", "Conecte-se à internet e abra o hub de novo. Se pedir, atualize o instalador primeiro.", raw}
	case strings.Contains(lower, "pasta do jogo não encontrada") || strings.Contains(lower, "the system cannot find the path") || strings.Contains(lower, "no such file or directory") && strings.Contains(lower, "pasta do jogo"):
		return Diagnostic{"BF-101", "Pasta do Brasfoot não encontrada", "O caminho selecionado não existe ou não está acessível.", "Clique em PROCURAR e selecione a pasta onde o Brasfoot está instalado (a que contém options.bcf e teams).", raw}
	case strings.Contains(lower, "options.bcf"):
		return Diagnostic{"BF-102", "Esta não é a pasta principal do Brasfoot", "O arquivo options.bcf está ausente ou não é um arquivo normal.", "Selecione a pasta raiz do jogo, por exemplo C:\\Brasfoot22-23, e não a subpasta teams.", raw}
	case strings.Contains(lower, "instruções") || strings.Contains(lower, "base não reconhecida") || strings.Contains(lower, "resultado não confere") || strings.Contains(lower, "resultado encadeado"):
		return Diagnostic{"BF-113", "Não foi possível preparar um arquivo do patch", "As instruções de atualização de um arquivo não se aplicaram à versão encontrada no seu jogo. Nenhum arquivo foi alterado.", "Atualize o hub e tente de novo. Se o erro continuar, envie os detalhes deste diagnóstico.", raw}
	case strings.Contains(lower, "não encontrei teams") || strings.Contains(lower, "estrutura de equipes"):
		return Diagnostic{"BF-103", "Estrutura de equipes não reconhecida", "A pasta teams não existe ou não contém arquivos .ban válidos suficientes.", "Verifique se escolheu o Brasfoot 2022-2023, e não uma pasta de saves, Downloads ou outro jogo.", raw}
	case strings.Contains(lower, "cópia original"):
		return Diagnostic{"BF-116", "O hub não tem a cópia original deste arquivo", "Para trocar ou remover este componente, o hub precisa do arquivo original do Brasfoot, e ele não foi guardado neste computador. Isso acontece quando o jogo já tinha recebido o patch por outro instalador ou foi copiado de outro computador.", "Restaure um backup em Backups ou reinstale o Brasfoot original e instale o patch de novo. Seus saves permanecem intactos.", raw}
	case strings.Contains(lower, "brasfoot ausente"):
		return Diagnostic{"BF-115", "Falta um arquivo do Brasfoot", "Um arquivo que faz parte da instalação original do jogo não está na pasta escolhida.", "Confira se escolheu a pasta certa do jogo. Se o arquivo foi apagado, reinstale o Brasfoot original e tente de novo. Seus saves permanecem intactos.", raw}
	case strings.Contains(lower, "arquivo ausente") || strings.Contains(lower, "arquivo não encontrado na instalação"):
		return Diagnostic{"BF-105", "Faltam arquivos do clube no seu Brasfoot", "Um dos clubes de 2026 não existe na pasta teams ou não pode ser lido.", "Confirme que o Brasfoot foi instalado corretamente. Não copie arquivos aleatórios de outras versões.", raw}
	case strings.Contains(lower, "pacote") || strings.Contains(lower, "manifest") || strings.Contains(lower, "hash corrompido"):
		return Diagnostic{"BF-106", "Pacote de elencos inválido", "A verificação de integridade do pacote da versão falhou.", "Abra o hub de novo para baixar a versão mais recente. Não altere manualmente os arquivos.", raw}
	case strings.Contains(lower, "permission") || strings.Contains(lower, "permissão") || strings.Contains(lower, "access is denied") || strings.Contains(lower, "acesso negado") || errors.Is(err, os.ErrPermission):
		return Diagnostic{"BF-107", "Sem permissão para atualizar os arquivos", "O Windows negou o acesso a um arquivo ou pasta necessária para a instalação.", "Feche o Brasfoot. Verifique a permissão de gravação da pasta do jogo; se necessário, execute o instalador como administrador.", raw}
	case strings.Contains(lower, "rollback incompleto"):
		return Diagnostic{"BF-109", "Restauração automática incompleta", "Uma falha ocorreu e não foi possível restaurar todos os arquivos de equipes.", "Não abra o Brasfoot ainda. Preserve a pasta de backups mostrada no diagnóstico e restaure os arquivos com segurança.", raw}
	case strings.Contains(lower, "originais restaurados"):
		return Diagnostic{"BF-108", "Instalação interrompida; originais restaurados", "A instalação não terminou, mas o instalador restaurou os arquivos das equipes.", "Mantenha o jogo fechado, confira o backup indicado abaixo e tente novamente após corrigir a causa.", raw}
	case strings.Contains(lower, "parcialmente instalado"):
		return Diagnostic{"BF-110", "Instalação anterior incompleta", "Parte das equipes já contém o patch e outra parte está na versão original.", "Não force a instalação. Restaure os arquivos da pasta de backup anterior para o mesmo diretório teams e tente novamente.", raw}
	case strings.Contains(lower, "espaço insuficiente"):
		return Diagnostic{"BF-111", "Pouco espaço em disco", "Não há espaço suficiente para cópias de segurança e substituição segura.", "Libere espaço na unidade do Brasfoot e na unidade de backups do Windows.", raw}
	default:
		return Diagnostic{"BF-199", "Não foi possível concluir a operação", "O hub encontrou uma falha que ainda não sabe explicar.", "Feche o Brasfoot e tente de novo. Se continuar, clique em Copiar detalhes e envie o texto pelo GitHub do projeto.", raw}
	}
}

func checkWritableTeams(game string) error {
	dir := filepath.Join(game, "teams")
	f, err := os.CreateTemp(dir, ".brassfoot-permission-check-*")
	if err != nil {
		return fmt.Errorf("sem permissão para gravar na pasta teams: %w", err)
	}
	name := f.Name()
	err = f.Close()
	removeErr := os.Remove(name)
	if err != nil {
		return err
	}
	if removeErr != nil {
		return fmt.Errorf("não foi possível limpar o teste de permissão: %w", removeErr)
	}
	return nil
}

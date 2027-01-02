package mega;

import best.a;
import java.awt.GraphicsEnvironment;
import java.io.File;
import java.io.FileOutputStream;
import java.io.OutputStreamWriter;
import java.io.PrintWriter;
import java.util.ArrayList;
import java.util.Date;
import javax.swing.JOptionPane;
import javax.swing.SwingUtilities;

public final class DayGuard {
    private static final long MAX_LOG = 1048576L;
    private static boolean noticed;

    private DayGuard() {
    }

    public static void event(a day, int moment) {
        ArrayList queue = moment == 0 ? day.r() : day.s();
        ArrayList pending = new ArrayList(queue);
        for (int i = 0; i < pending.size(); i++) {
            Object name = pending.get(i);
            queue.clear();
            queue.add(name);
            boolean recoverable = DayRecovery.handles(name, moment);
            Object previous = recoverable ? DayRecovery.before() : null;
            try {
                day.f(moment);
            } catch (Throwable error) {
                rethrowDeath(error);
                if (recoverable && DayRecovery.after(previous)) note("etapa recuperada: evento " + name, error);
                else skipped(error, "evento " + name);
            }
        }
        queue.clear();
    }

    public static void skipped(Throwable error, String step) {
        rethrowDeath(error);
        write("etapa pulada: " + step, error);
        if (noticed) return;
        noticed = true;
        notice("Uma etapa do calendário falhou e foi pulada para a carreira continuar.");
    }

    public static void note(String what, Throwable error) {
        rethrowDeath(error);
        write(what, error);
    }

    public static void failed(Throwable error) {
        rethrowDeath(error);
        write("o dia nao avancou", error);
        notice("O jogo não conseguiu abrir o próximo dia.");
    }

    private static void rethrowDeath(Throwable error) {
        if (error instanceof ThreadDeath) throw (ThreadDeath) error;
    }

    public static File logFile() {
        String base = System.getenv("LOCALAPPDATA");
        File folder = new File(base == null || base.isEmpty() ? System.getProperty("java.io.tmpdir") : base, "BrassfootPatch2026");
        return new File(folder, "avanco-erros.log");
    }

    private static String position() {
        try {
            best.f game = c.a.SR;
            return "temporada=" + game.H() + " ano=" + game.op() + " dia=" + game.J() + " estaduais=" + game.isJogaEstadual()
                    + " regionais=" + game.isJogaRegionais() + " internacionais=" + game.isJogaIntClubes()
                    + " selecoes=" + game.isJogaSelecoesAll();
        } catch (Throwable error) {
            return "carreira indisponivel";
        }
    }

    private static synchronized void write(String what, Throwable error) {
        PrintWriter out = null;
        try {
            File file = logFile();
            file.getParentFile().mkdirs();
            out = new PrintWriter(new OutputStreamWriter(new FileOutputStream(file, file.length() < MAX_LOG), "UTF-8"));
            out.println(new Date() + " | " + what + " | " + position() + " | java=" + System.getProperty("java.version"));
            error.printStackTrace(out);
        } catch (Throwable ignored) {
            error.printStackTrace();
        } finally {
            if (out != null) out.close();
        }
    }

    private static void notice(final String text) {
        if (GraphicsEnvironment.isHeadless()) return;
        SwingUtilities.invokeLater(new Runnable() {
            public void run() {
                JOptionPane.showMessageDialog(null, text + "\n\nPara ajudar a corrigir, envie este arquivo ao projeto:\n"
                        + logFile().getPath(), "Brasfoot Mega Patch", JOptionPane.WARNING_MESSAGE);
            }
        });
    }
}

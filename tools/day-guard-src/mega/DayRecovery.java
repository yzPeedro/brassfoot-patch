package mega;

import best.Z;
import best.ah;
import components.aD;
import f.B;
import f.s;
import java.util.ArrayList;
import java.util.Collection;
import java.util.Collections;

public final class DayRecovery {
    private static final int BRAZIL = 29;
    private static final int CUP_TEAMS = 128;

    private DayRecovery() {
    }

    public static boolean handles(Object event, int moment) {
        return moment == 1 && "cD".equals(event);
    }

    public static Object before() {
        try {
            dropBrokenEntries();
        } catch (Throwable error) {
            DayGuard.note("lista dos estaduais nao conferida", error);
        }
        Z country = brazil();
        return country == null || country.jq() == null ? null : country.jq().yf();
    }

    public static boolean after(Object previousCup) {
        Z country = brazil();
        if (country == null) return true;
        boolean league = false;
        try {
            league = completeSerieD(country);
        } catch (Throwable error) {
            DayGuard.note("Serie D nao recuperada", error);
        }
        boolean cup = completeCup(country, previousCup, false) || completeCup(country, previousCup, true);
        return league && cup;
    }

    public static void direct(ArrayList teams) {
        teams.removeAll(Collections.singleton(null));
    }

    private static Z brazil() {
        Z country = c.a.SR.o(BRAZIL);
        return country != null && c.a.SR.bk() && country.eb().size() == 4 ? country : null;
    }

    private static void add(ArrayList list, Object team) {
        if (team != null && !list.contains(team)) list.add(team);
    }

    private static void dropBrokenEntries() {
        ArrayList entries = c.a.SR.bx();
        for (int i = entries.size() - 1; i >= 0; i--) {
            aD entry = (aD) entries.get(i);
            if (entry == null || entry.vD() == null) entries.remove(i);
        }
    }

    private static boolean completeSerieD(Z country) {
        s league = ((B) country.eb().get(3)).yi();
        if (league == null || !league.yK().isEmpty()) return true;
        ArrayList pool = new ArrayList();
        ArrayList clubs = ranked(country.jg());
        for (int i = 0; i < clubs.size() && pool.size() < league.getnTimes(); i++) {
            if (((ah) clubs.get(i)).getDivisao() == 0) pool.add(clubs.get(i));
        }
        if (pool.size() != league.getnTimes()) return false;
        league.aN(false);
        league.yK().addAll(pool);
        country.ek().removeAll((Collection) pool);
        league.aN(false);
        league.setDivisao(4);
        league.yI();
        league.yH();
        return true;
    }

    private static boolean completeCup(Z country, Object previous, boolean simple) {
        if (country.jq() != null && country.jq().yf() != null && country.jq().yf() != previous) return true;
        try {
            ArrayList clubs = new ArrayList();
            for (int d = 0; d < 3; d++) clubs.addAll(((B) country.eb().get(d)).yi().yK());
            ArrayList others = ranked(country.jg());
            for (int i = 0; i < others.size() && clubs.size() < CUP_TEAMS; i++) add(clubs, others.get(i));
            clubs.removeAll(Collections.singleton(null));
            country.a(clubs, simple, "criaSerieDCopa");
        } catch (Throwable error) {
            DayGuard.note(simple ? "Copa do Brasil simples nao recuperada" : "Copa do Brasil nao recuperada", error);
        }
        return country.jq() != null && country.jq().yf() != null && country.jq().yf() != previous;
    }

    private static ArrayList ranked(Collection clubs) {
        ArrayList list = new ArrayList(clubs);
        list.removeAll(Collections.singleton(null));
        Collections.sort(list, h.a.abm);
        return list;
    }
}

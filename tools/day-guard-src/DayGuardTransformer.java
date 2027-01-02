import java.net.URL;
import java.net.URLClassLoader;
import java.nio.file.Files;
import java.nio.file.Path;
import jdk.internal.org.objectweb.asm.ClassReader;
import jdk.internal.org.objectweb.asm.ClassWriter;
import jdk.internal.org.objectweb.asm.Opcodes;
import jdk.internal.org.objectweb.asm.tree.AbstractInsnNode;
import jdk.internal.org.objectweb.asm.tree.ClassNode;
import jdk.internal.org.objectweb.asm.tree.FieldInsnNode;
import jdk.internal.org.objectweb.asm.tree.InsnList;
import jdk.internal.org.objectweb.asm.tree.InsnNode;
import jdk.internal.org.objectweb.asm.tree.LabelNode;
import jdk.internal.org.objectweb.asm.tree.LdcInsnNode;
import jdk.internal.org.objectweb.asm.tree.MethodInsnNode;
import jdk.internal.org.objectweb.asm.tree.MethodNode;
import jdk.internal.org.objectweb.asm.tree.TryCatchBlockNode;
import jdk.internal.org.objectweb.asm.tree.VarInsnNode;

public final class DayGuardTransformer {
    private static final String GUARD = "mega/DayGuard";

    private DayGuardTransformer() {
    }

    private static MethodNode method(ClassNode owner, String name, String desc) {
        for (MethodNode candidate : owner.methods) {
            if (candidate.name.equals(name) && candidate.desc.equals(desc)) return candidate;
        }
        throw new IllegalStateException("missing " + name + desc);
    }

    private static void requireUnpatched(ClassNode owner) {
        for (MethodNode method : owner.methods) {
            for (AbstractInsnNode node : method.instructions) {
                if (node instanceof MethodInsnNode call && GUARD.equals(call.owner)) {
                    throw new IllegalStateException("already patched: " + method.name);
                }
            }
        }
    }

    private static void guardEvents(ClassNode owner) {
        MethodNode target = method(owner, "q", "(I)V");
        int replaced = 0;
        for (AbstractInsnNode node : target.instructions.toArray()) {
            if (node instanceof MethodInsnNode call && "best/a".equals(call.owner) && "f".equals(call.name)
                    && "(I)V".equals(call.desc)) {
                target.instructions.set(node, new MethodInsnNode(Opcodes.INVOKESTATIC, GUARD, "event", "(Lbest/a;I)V", false));
                replaced++;
            }
        }
        if (replaced != 2) throw new IllegalStateException("expected 2 event calls, found " + replaced);
    }

    private static void guardBody(ClassNode owner, String name, String step) {
        MethodNode target = method(owner, name, "()V");
        LabelNode start = new LabelNode();
        LabelNode end = new LabelNode();
        LabelNode handler = new LabelNode();
        target.instructions.insert(start);
        InsnList tail = new InsnList();
        tail.add(end);
        tail.add(handler);
        if (step == null) {
            tail.add(new MethodInsnNode(Opcodes.INVOKESTATIC, GUARD, "failed", "(Ljava/lang/Throwable;)V", false));
        } else {
            tail.add(new LdcInsnNode(step));
            tail.add(new MethodInsnNode(Opcodes.INVOKESTATIC, GUARD, "skipped", "(Ljava/lang/Throwable;Ljava/lang/String;)V", false));
        }
        tail.add(new InsnNode(Opcodes.RETURN));
        target.instructions.add(tail);
        target.tryCatchBlocks.add(new TryCatchBlockNode(start, end, handler, "java/lang/Throwable"));
    }

    private static void dropMissingChampions(ClassNode owner) {
        InsnList head = new InsnList();
        head.add(new VarInsnNode(Opcodes.ALOAD, 0));
        head.add(new FieldInsnNode(Opcodes.GETFIELD, "f/f", "afU", "Ljava/util/ArrayList;"));
        head.add(new MethodInsnNode(Opcodes.INVOKESTATIC, "mega/DayRecovery", "direct", "(Ljava/util/ArrayList;)V", false));
        method(owner, "Bf", "()V").instructions.insert(head);
    }

    public static void main(String[] args) throws Exception {
        if (args.length != 3) throw new IllegalArgumentException("INPUT OUTPUT GAME_JAR");
        ClassNode owner = new ClassNode();
        new ClassReader(Files.readAllBytes(Path.of(args[0]))).accept(owner, 0);
        if ("f/f".equals(owner.name)) {
            dropMissingChampions(owner);
        } else {
            requireUnpatched(owner);
            guardEvents(owner);
            guardBody(owner, "au", "emprestimos");
            guardBody(owner, "av", "jogadores a venda");
            guardBody(owner, "aw", "obras do estadio");
            guardBody(owner, "ax", null);
        }
        final URLClassLoader loader = new URLClassLoader(new URL[]{Path.of(args[2]).toUri().toURL()}, null);
        ClassWriter writer = new ClassWriter(ClassWriter.COMPUTE_FRAMES) {
            @Override
            protected String getCommonSuperClass(String a, String b) {
                try {
                    Class<?> first = Class.forName(a.replace('/', '.'), false, loader);
                    Class<?> second = Class.forName(b.replace('/', '.'), false, loader);
                    if (first.isAssignableFrom(second)) return a;
                    if (second.isAssignableFrom(first)) return b;
                    if (first.isInterface() || second.isInterface()) return "java/lang/Object";
                    do {
                        first = first.getSuperclass();
                    } while (!first.isAssignableFrom(second));
                    return first.getName().replace('.', '/');
                } catch (ClassNotFoundException error) {
                    throw new IllegalStateException(error);
                }
            }
        };
        owner.accept(writer);
        Files.write(Path.of(args[1]), writer.toByteArray());
    }
}

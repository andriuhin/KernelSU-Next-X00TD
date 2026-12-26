#!/usr/bin/env python3
import re
from pathlib import Path


def insert_after_pattern(path_str: str, pattern: str, insertion: str) -> None:
    p = Path(path_str)
    text = p.read_text(encoding="utf-8")
    new_text, count = re.subn(
        pattern, r"\g<0>" + insertion, text, count=1, flags=re.MULTILINE
    )
    assert count == 1, f"Pattern not found or matched multiple times in {path_str}: {pattern}"
    p.write_text(new_text, encoding="utf-8")


def insert_before_pattern(path_str: str, pattern: str, insertion: str) -> None:
    p = Path(path_str)
    text = p.read_text(encoding="utf-8")
    new_text, count = re.subn(
        pattern, insertion + r"\g<0>", text, count=1, flags=re.MULTILINE
    )
    assert count == 1, f"Pattern not found or matched multiple times in {path_str}: {pattern}"
    p.write_text(new_text, encoding="utf-8")


def main() -> None:
    # 1. kernel/reboot.c
    insert_before_pattern(
        "kernel/reboot.c",
        r"^SYSCALL_DEFINE4\(reboot,",
        "#ifdef CONFIG_KSU_MANUAL_HOOK\n"
        "extern int ksu_handle_sys_reboot(int magic1, int magic2, unsigned int cmd, void __user **arg);\n"
        "#endif\n\n",
    )
    insert_after_pattern(
        "kernel/reboot.c",
        r"^SYSCALL_DEFINE4\(reboot,[^\{]+\{\n",
        "#ifdef CONFIG_KSU_MANUAL_HOOK\n"
        "\tksu_handle_sys_reboot(magic1, magic2, cmd, &arg);\n"
        "#endif\n",
    )

    # 2. fs/exec.c
    insert_before_pattern(
        "fs/exec.c",
        r"^int do_execve\(struct filename \*filename,",
        "#ifdef CONFIG_KSU_MANUAL_HOOK\n"
        "extern bool ksu_execveat_hook __read_mostly;\n"
        "extern int ksu_handle_execveat(int *fd, struct filename **filename_ptr, void *argv, void *envp, int *flags);\n"
        "extern int ksu_handle_execveat_sucompat(int *fd, struct filename **filename_ptr, void *argv, void *envp, int *flags);\n"
        "#endif\n\n",
    )
    insert_after_pattern(
        "fs/exec.c",
        r"^int do_execve\(struct filename \*filename,[^\{]+\{\n"
        r"\tstruct user_arg_ptr argv = \{ \.ptr\.native = __argv \};\n"
        r"\tstruct user_arg_ptr envp = \{ \.ptr\.native = __envp \};\n",
        "#ifdef CONFIG_KSU_MANUAL_HOOK\n"
        "\tif (unlikely(ksu_execveat_hook))\n"
        "\t\tksu_handle_execveat((int *)AT_FDCWD, &filename, &argv, &envp, 0);\n"
        "\telse\n"
        "\t\tksu_handle_execveat_sucompat((int *)AT_FDCWD, &filename, &argv, &envp, 0);\n"
        "#endif\n",
    )
    insert_after_pattern(
        "fs/exec.c",
        r"^static int compat_do_execve\(struct filename \*filename,[^\{]+\{\n"
        r"\tstruct user_arg_ptr argv = \{\n"
        r"\t\t\.is_compat = true,\n"
        r"\t\t\.ptr\.compat = __argv,\n"
        r"\t\};\n"
        r"\tstruct user_arg_ptr envp = \{\n"
        r"\t\t\.is_compat = true,\n"
        r"\t\t\.ptr\.compat = __envp,\n"
        r"\t\};\n",
        "#ifdef CONFIG_KSU_MANUAL_HOOK\n"
        "\tif (unlikely(ksu_execveat_hook))\n"
        "\t\tksu_handle_execveat((int *)AT_FDCWD, &filename, &argv, &envp, 0);\n"
        "\telse\n"
        "\t\tksu_handle_execveat_sucompat((int *)AT_FDCWD, &filename, &argv, &envp, 0);\n"
        "#endif\n",
    )

    # 3. fs/open.c
    insert_before_pattern(
        "fs/open.c",
        r"^SYSCALL_DEFINE3\(faccessat,",
        "#ifdef CONFIG_KSU_MANUAL_HOOK\n"
        "extern int ksu_handle_faccessat(int *dfd, const char __user **filename_user, int *mode, int *flags);\n"
        "#endif\n\n",
    )
    insert_after_pattern(
        "fs/open.c",
        r"^SYSCALL_DEFINE3\(faccessat,[^\{]+\{\n",
        "#ifdef CONFIG_KSU_MANUAL_HOOK\n"
        "\tksu_handle_faccessat(&dfd, &filename, &mode, NULL);\n"
        "#endif\n",
    )

    # 4. fs/read_write.c
    insert_before_pattern(
        "fs/read_write.c",
        r"^SYSCALL_DEFINE3\(read,",
        "#ifdef CONFIG_KSU_MANUAL_HOOK\n"
        "extern bool ksu_vfs_read_hook __read_mostly;\n"
        "extern int ksu_handle_sys_read(unsigned int fd, char __user **buf_ptr, size_t *count_ptr);\n"
        "#endif\n\n",
    )
    insert_after_pattern(
        "fs/read_write.c",
        r"^SYSCALL_DEFINE3\(read,[^\{]+\{\n",
        "#ifdef CONFIG_KSU_MANUAL_HOOK\n"
        "\tif (unlikely(ksu_vfs_read_hook))\n"
        "\t\tksu_handle_sys_read(fd, &buf, &count);\n"
        "#endif\n",
    )

    # 5. fs/stat.c
    stat_p = Path("fs/stat.c")
    stat_text = stat_p.read_text(encoding="utf-8")

    m_newfstat = re.search(
        r"^SYSCALL_DEFINE2\(newfstat,[\s\S]*?^\}", stat_text, flags=re.MULTILINE
    )
    assert m_newfstat, "SYSCALL_DEFINE2(newfstat) not found in fs/stat.c"
    newfstat_body = m_newfstat.group(0)
    newfstat_body_patched, c1 = re.subn(
        r"(\treturn error;\n\})$",
        r"#ifdef CONFIG_KSU_MANUAL_HOOK\n\tksu_handle_newfstat_ret(&fd, &statbuf);\n#endif\n\g<1>",
        newfstat_body,
        count=1,
        flags=re.MULTILINE,
    )
    assert c1 == 1, "return error not found in SYSCALL_DEFINE2(newfstat)"
    stat_text = (
        stat_text[: m_newfstat.start()]
        + newfstat_body_patched
        + stat_text[m_newfstat.end() :]
    )
    stat_p.write_text(stat_text, encoding="utf-8")

    insert_before_pattern(
        "fs/stat.c",
        r"^SYSCALL_DEFINE4\(newfstatat,",
        "#ifdef CONFIG_KSU_MANUAL_HOOK\n"
        "extern int ksu_handle_stat(int *dfd, const char __user **filename_user, int *flags);\n"
        "extern void ksu_handle_newfstat_ret(unsigned int *fd, struct stat __user **statbuf_ptr);\n"
        "#endif\n\n",
    )
    insert_after_pattern(
        "fs/stat.c",
        r"^SYSCALL_DEFINE4\(newfstatat,[^\{]+\{\n",
        "#ifdef CONFIG_KSU_MANUAL_HOOK\n"
        "\tksu_handle_stat(&dfd, &filename, &flag);\n"
        "#endif\n",
    )

    # 6. kernel/sys.c
    insert_before_pattern(
        "kernel/sys.c",
        r"^long __sys_setresuid\(",
        "#ifdef CONFIG_KSU_MANUAL_HOOK\n"
        "extern int ksu_handle_setresuid(uid_t ruid, uid_t euid, uid_t suid);\n"
        "#endif\n\n",
    )
    insert_after_pattern(
        "kernel/sys.c",
        r"^long __sys_setresuid\([^\{]+\{\n",
        "#ifdef CONFIG_KSU_MANUAL_HOOK\n"
        "\tksu_handle_setresuid(ruid, euid, suid);\n"
        "#endif\n",
    )

    # 7. drivers/input/input.c
    insert_before_pattern(
        "drivers/input/input.c",
        r"^static void input_handle_event\(",
        "#ifdef CONFIG_KSU_MANUAL_HOOK\n"
        "extern bool ksu_input_hook __read_mostly;\n"
        "extern int ksu_handle_input_handle_event(unsigned int *type, unsigned int *code, int *value);\n"
        "#endif\n\n",
    )
    insert_after_pattern(
        "drivers/input/input.c",
        r"^static void input_handle_event\([^\{]+\{\n",
        "#ifdef CONFIG_KSU_MANUAL_HOOK\n"
        "\tif (unlikely(ksu_input_hook))\n"
        "\t\tksu_handle_input_handle_event(&type, &code, &value);\n"
        "#endif\n",
    )

    print("Все 7 ручных хуков KernelSU Next успешно применены.")


if __name__ == "__main__":
    main()

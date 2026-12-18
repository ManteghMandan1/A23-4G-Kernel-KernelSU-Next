#!/usr/bin/env python3
from pathlib import Path

ROOT = Path(".")


def read(p):
    return (ROOT / p).read_text(encoding="utf-8", errors="surrogateescape")


def write(p, s):
    (ROOT / p).write_text(s, encoding="utf-8", errors="surrogateescape")


def rep(p, old, new, count=1):
    s = read(p)
    n = s.count(old)
    if n < 1:
        raise SystemExit(f"ANCHOR NOT FOUND in {p}:\n{old[:300]!r}")
    if count == 1 and n != 1:
        raise SystemExit(f"ANCHOR NOT UNIQUE ({n}) in {p}:\n{old[:200]!r}")
    write(p, s.replace(old, new, count))


# 1. root config fragment
write(
    "arch/arm64/configs/fragments/root.config",
    """# KernelSU-Next (legacy, manual hook) + SUSFS configuration
CONFIG_KSU=y
CONFIG_KSU_MANUAL_HOOK=y
# CONFIG_KSU_SYSCALL_TABLE_HOOK is not set
# CONFIG_KSU_KPROBES_HOOK is not set
CONFIG_KSU_SUSFS=y
CONFIG_KSU_SUSFS_SUS_PATH=y
CONFIG_KSU_SUSFS_SUS_MOUNT=y
CONFIG_KSU_SUSFS_SUS_KSTAT=y
CONFIG_KSU_SUSFS_SPOOF_UNAME=y
CONFIG_KSU_SUSFS_HIDE_KSU_SUSFS_SYMBOLS=y
CONFIG_KSU_SUSFS_SPOOF_CMDLINE_OR_BOOTCONFIG=y
CONFIG_KSU_SUSFS_OPEN_REDIRECT=y
CONFIG_KSU_SUSFS_SUS_MAP=y
# CONFIG_KSU_SUSFS_ENABLE_LOG is not set
# CONFIG_KSU_DEBUG is not set
""",
)

# 2. fs/exec.c
rep(
    "fs/exec.c",
    """#ifdef CONFIG_KSU_SUSFS
extern struct static_key_true ksu_su_compat_enabled;
extern struct static_key_true susfs_is_sdcard_android_data_not_decrypted;
extern bool __ksu_is_allow_uid_for_current(uid_t uid);
extern int ksu_handle_execveat(int *fd, struct filename **filename_ptr, void *argv,
			void *envp, int *flags);
extern int ksu_handle_execveat_sucompat(int *fd, struct filename **filename_ptr, void *argv,
				void *envp, int *flags);
#endif
""",
    "",
)
rep(
    "fs/exec.c",
    """#ifdef CONFIG_KSU_SUSFS
	if (likely(susfs_is_current_proc_umounted()))
		goto orig_flow;
	if (static_branch_likely(&ksu_su_compat_enabled)) {
		if (static_branch_unlikely(&susfs_is_sdcard_android_data_not_decrypted))
		ksu_handle_execveat(&fd, &filename, &argv, &envp, &flags);
	else
		ksu_handle_execveat_sucompat(&fd, &filename, &argv, &envp, &flags);
	}
orig_flow:
#endif

""",
    "",
)
rep(
    "fs/exec.c",
    """SYSCALL_DEFINE3(execve,
		const char __user *, filename,
		const char __user *const __user *, argv,
		const char __user *const __user *, envp)
{
	return do_execve(getname(filename), argv, envp);
}

SYSCALL_DEFINE5(execveat,
		int, fd, const char __user *, filename,
		const char __user *const __user *, argv,
		const char __user *const __user *, envp,
		int, flags)
{
	int lookup_flags = (flags & AT_EMPTY_PATH) ? LOOKUP_EMPTY : 0;

	return do_execveat(fd,
			   getname_flags(filename, lookup_flags, NULL),
			   argv, envp, flags);
}

#ifdef CONFIG_COMPAT
COMPAT_SYSCALL_DEFINE3(execve, const char __user *, filename,
	const compat_uptr_t __user *, argv,
	const compat_uptr_t __user *, envp)
{
	return compat_do_execve(getname(filename), argv, envp);
}

COMPAT_SYSCALL_DEFINE5(execveat, int, fd,
		       const char __user *, filename,
		       const compat_uptr_t __user *, argv,
		       const compat_uptr_t __user *, envp,
		       int,  flags)
{
	int lookup_flags = (flags & AT_EMPTY_PATH) ? LOOKUP_EMPTY : 0;

	return compat_do_execveat(fd,
				  getname_flags(filename, lookup_flags, NULL),
				  argv, envp, flags);
}
#endif""",
    """#if defined(CONFIG_KSU) && defined(CONFIG_KSU_MANUAL_HOOK)
__attribute__((hot))
extern int ksu_handle_execve_ksud(const char __user *filename_user,
				  const char __user *const __user *argv);
extern long ksu_handle_execve_sucompat_manual(const char __user **filename_user,
					      const char __user *const __user *argv_user,
					      bool execveat, int fd, int flags);
#endif

SYSCALL_DEFINE3(execve,
		const char __user *, filename,
		const char __user *const __user *, argv,
		const char __user *const __user *, envp)
{
#if defined(CONFIG_KSU) && defined(CONFIG_KSU_MANUAL_HOOK)
	ksu_handle_execve_ksud(filename, argv);
	ksu_handle_execve_sucompat_manual(&filename, argv, false, AT_FDCWD, 0);
#endif
	return do_execve(getname(filename), argv, envp);
}

SYSCALL_DEFINE5(execveat,
		int, fd, const char __user *, filename,
		const char __user *const __user *, argv,
		const char __user *const __user *, envp,
		int, flags)
{
	int lookup_flags = (flags & AT_EMPTY_PATH) ? LOOKUP_EMPTY : 0;

#if defined(CONFIG_KSU) && defined(CONFIG_KSU_MANUAL_HOOK)
	if (fd == AT_FDCWD && flags == 0) {
		ksu_handle_execve_ksud(filename, argv);
		ksu_handle_execve_sucompat_manual(&filename, argv, true, fd, flags);
	}
#endif
	return do_execveat(fd,
			   getname_flags(filename, lookup_flags, NULL),
			   argv, envp, flags);
}

#ifdef CONFIG_COMPAT
#if defined(CONFIG_KSU) && defined(CONFIG_KSU_MANUAL_HOOK)
extern int ksu_handle_compat_execve_ksud(const char __user *filename_user,
					 const compat_uptr_t __user *argv);
#endif

COMPAT_SYSCALL_DEFINE3(execve, const char __user *, filename,
	const compat_uptr_t __user *, argv,
	const compat_uptr_t __user *, envp)
{
#if defined(CONFIG_KSU) && defined(CONFIG_KSU_MANUAL_HOOK)
	ksu_handle_compat_execve_ksud(filename, argv);
	ksu_handle_execve_sucompat_manual(&filename, NULL, false, AT_FDCWD, 0);
#endif
	return compat_do_execve(getname(filename), argv, envp);
}

COMPAT_SYSCALL_DEFINE5(execveat, int, fd,
		       const char __user *, filename,
		       const compat_uptr_t __user *, argv,
		       const compat_uptr_t __user *, envp,
		       int,  flags)
{
	int lookup_flags = (flags & AT_EMPTY_PATH) ? LOOKUP_EMPTY : 0;

#if defined(CONFIG_KSU) && defined(CONFIG_KSU_MANUAL_HOOK)
	if (fd == AT_FDCWD && flags == 0) {
		ksu_handle_compat_execve_ksud(filename, argv);
		ksu_handle_execve_sucompat_manual(&filename, NULL, true, fd, flags);
	}
#endif
	return compat_do_execveat(fd,
				  getname_flags(filename, lookup_flags, NULL),
				  argv, envp, flags);
}
#endif""",
)

# 3. fs/open.c
rep(
    "fs/open.c",
    """#ifdef CONFIG_KSU_SUSFS
extern struct static_key_true ksu_su_compat_enabled;
extern bool __ksu_is_allow_uid_for_current(uid_t uid);
extern int ksu_handle_faccessat(int *dfd, const char __user **filename_user, int *mode,
			int *flags);
#endif
long do_faccessat(int dfd, const char __user *filename, int mode)""",
    """long do_faccessat(int dfd, const char __user *filename, int mode)""",
)
rep(
    "fs/open.c",
    """#ifdef CONFIG_KSU_SUSFS
	if (likely(susfs_is_current_proc_umounted()))
		goto orig_flow;
	if (static_branch_likely(&ksu_su_compat_enabled))
		if (unlikely(__ksu_is_allow_uid_for_current(current_uid().val))) {
			ksu_handle_faccessat(&dfd, &filename, &mode, NULL);
	}

orig_flow:
#endif
""",
    "",
)
rep(
    "fs/open.c",
    """SYSCALL_DEFINE3(faccessat, int, dfd, const char __user *, filename, int, mode)
{
	return do_faccessat(dfd, filename, mode);
}""",
    """#if defined(CONFIG_KSU) && defined(CONFIG_KSU_MANUAL_HOOK)
__attribute__((hot))
extern int ksu_handle_faccessat(int *dfd, const char __user **filename_user,
				int *mode, int *flags);
#endif

SYSCALL_DEFINE3(faccessat, int, dfd, const char __user *, filename, int, mode)
{
#if defined(CONFIG_KSU) && defined(CONFIG_KSU_MANUAL_HOOK)
	ksu_handle_faccessat(&dfd, &filename, &mode, NULL);
#endif
	return do_faccessat(dfd, filename, mode);
}""",
)

# 4. fs/stat.c
rep(
    "fs/stat.c",
    """#ifdef CONFIG_KSU_SUSFS
extern struct static_key_true ksu_is_init_rc_hook_enabled;
extern void ksu_handle_vfs_fstat(int fd, loff_t *kstat_size_ptr);
#endif // #ifdef CONFIG_KSU_SUSFS

""",
    "",
)
rep(
    "fs/stat.c",
    """#ifdef CONFIG_KSU_SUSFS
		if (static_branch_unlikely(&ksu_is_init_rc_hook_enabled))
			ksu_handle_vfs_fstat(fd, &stat->size);
#endif // #ifdef CONFIG_KSU_SUSFS

""",
    "",
)
rep(
    "fs/stat.c",
    """#ifdef CONFIG_KSU_SUSFS
extern struct static_key_true ksu_su_compat_enabled;
extern bool __ksu_is_allow_uid_for_current(uid_t uid);
extern int ksu_handle_stat(int *dfd, const char __user **filename_user, int *flags);
#endif

""",
    "",
)
rep(
    "fs/stat.c",
    """#ifdef CONFIG_KSU_SUSFS
	if (likely(susfs_is_current_proc_umounted()))
		goto orig_flow;
	if (static_branch_likely(&ksu_su_compat_enabled)) {
		if (unlikely(__ksu_is_allow_uid_for_current(current_uid().val)))
			ksu_handle_stat(&dfd, &filename, &flags);
	}
orig_flow:
#endif

""",
    "",
)
rep(
    "fs/stat.c",
    """SYSCALL_DEFINE4(newfstatat, int, dfd, const char __user *, filename,
		struct stat __user *, statbuf, int, flag)
{
	struct kstat stat;
	int error;

	error = vfs_fstatat(dfd, filename, &stat, flag);""",
    """#if defined(CONFIG_KSU) && defined(CONFIG_KSU_MANUAL_HOOK)
__attribute__((hot))
extern int ksu_handle_stat(int *dfd, const char __user **filename_user,
			   int *flags);
#endif

SYSCALL_DEFINE4(newfstatat, int, dfd, const char __user *, filename,
		struct stat __user *, statbuf, int, flag)
{
	struct kstat stat;
	int error;

#if defined(CONFIG_KSU) && defined(CONFIG_KSU_MANUAL_HOOK)
	ksu_handle_stat(&dfd, &filename, &flag);
#endif
	error = vfs_fstatat(dfd, filename, &stat, flag);""",
)
rep(
    "fs/stat.c",
    """SYSCALL_DEFINE4(fstatat64, int, dfd, const char __user *, filename,
		struct stat64 __user *, statbuf, int, flag)
{
	struct kstat stat;
	int error;

	error = vfs_fstatat(dfd, filename, &stat, flag);""",
    """SYSCALL_DEFINE4(fstatat64, int, dfd, const char __user *, filename,
		struct stat64 __user *, statbuf, int, flag)
{
	struct kstat stat;
	int error;

#if defined(CONFIG_KSU) && defined(CONFIG_KSU_MANUAL_HOOK)
	ksu_handle_stat(&dfd, &filename, &flag);
#endif
	error = vfs_fstatat(dfd, filename, &stat, flag);""",
)
rep(
    "fs/stat.c",
    """COMPAT_SYSCALL_DEFINE4(newfstatat, unsigned int, dfd,
		       const char __user *, filename,
		       struct compat_stat __user *, statbuf, int, flag)
{
	struct kstat stat;
	int error;

	error = vfs_fstatat(dfd, filename, &stat, flag);""",
    """COMPAT_SYSCALL_DEFINE4(newfstatat, unsigned int, dfd,
		       const char __user *, filename,
		       struct compat_stat __user *, statbuf, int, flag)
{
	struct kstat stat;
	int error;
#if defined(CONFIG_KSU) && defined(CONFIG_KSU_MANUAL_HOOK)
	int ksu_dfd = (int)dfd;
#endif

#if defined(CONFIG_KSU) && defined(CONFIG_KSU_MANUAL_HOOK)
	ksu_handle_stat(&ksu_dfd, &filename, &flag);
	dfd = ksu_dfd;
#endif
	error = vfs_fstatat(dfd, filename, &stat, flag);""",
)

# 5. fs/read_write.c
rep(
    "fs/read_write.c",
    """#ifdef CONFIG_KSU
extern struct static_key_true ksu_is_init_rc_hook_enabled;
extern __attribute__((cold)) int ksu_handle_sys_read(unsigned int fd);
#endif
SYSCALL_DEFINE3(read, unsigned int, fd, char __user *, buf, size_t, count)
{
#ifdef CONFIG_KSU
	if (static_branch_unlikely(&ksu_is_init_rc_hook_enabled))
		ksu_handle_sys_read(fd);
#endif
	return ksys_read(fd, buf, count);
}""",
    """#if defined(CONFIG_KSU) && defined(CONFIG_KSU_MANUAL_HOOK)
extern bool ksu_init_rc_hook __read_mostly;
extern void ksu_handle_sys_read(unsigned int fd);
#endif

SYSCALL_DEFINE3(read, unsigned int, fd, char __user *, buf, size_t, count)
{
#if defined(CONFIG_KSU) && defined(CONFIG_KSU_MANUAL_HOOK)
	if (unlikely(ksu_init_rc_hook))
		ksu_handle_sys_read(fd);
#endif
	return ksys_read(fd, buf, count);
}""",
)

# 6. drivers/input/input.c
rep(
    "drivers/input/input.c",
    """#ifdef CONFIG_KSU
extern struct static_key_true ksu_is_input_hook_enabled;
extern int ksu_handle_input_handle_event(unsigned int *type, unsigned int *code, int *value);
#endif

static void input_handle_event(struct input_dev *dev,
			       unsigned int type, unsigned int code, int value)
{
	int disposition = input_get_disposition(dev, type, code, &value);

#ifdef CONFIG_KSU_SUSFS
	if (static_branch_unlikely(&ksu_is_input_hook_enabled))
		ksu_handle_input_handle_event(&type, &code, &value);
#endif
""",
    """static void input_handle_event(struct input_dev *dev,
			       unsigned int type, unsigned int code, int value)
{
	int disposition = input_get_disposition(dev, type, code, &value);
""",
)
rep(
    "drivers/input/input.c",
    """void input_event(struct input_dev *dev,
		 unsigned int type, unsigned int code, int value)
{
	unsigned long flags;

	if (is_event_supported(type, dev->evbit, EV_MAX)) {""",
    """#if defined(CONFIG_KSU) && defined(CONFIG_KSU_MANUAL_HOOK)
extern bool ksu_input_hook __read_mostly;
extern int ksu_handle_input_handle_event(unsigned int *type,
					 unsigned int *code, int *value);
#endif

void input_event(struct input_dev *dev,
		 unsigned int type, unsigned int code, int value)
{
	unsigned long flags;

#if defined(CONFIG_KSU) && defined(CONFIG_KSU_MANUAL_HOOK)
	if (unlikely(ksu_input_hook))
		ksu_handle_input_handle_event(&type, &code, &value);
#endif

	if (is_event_supported(type, dev->evbit, EV_MAX)) {""",
)

# 7. kernel/reboot.c
rep(
    "kernel/reboot.c",
    """#ifdef CONFIG_KSU_SUSFS
extern int ksu_handle_sys_reboot(int magic1, int magic2, unsigned int cmd, void __user **arg);
#endif

SYSCALL_DEFINE4(reboot, int, magic1, int, magic2, unsigned int, cmd,
		void __user *, arg)
{
	struct pid_namespace *pid_ns = task_active_pid_ns(current);
	char buffer[256];
	int ret = 0;
#ifdef CONFIG_KSU_SUSFS
    if (system_state == SYSTEM_RUNNING) {
        ksu_handle_sys_reboot(magic1, magic2, cmd, &arg);
    }
#endif
""",
    """#if defined(CONFIG_KSU) && defined(CONFIG_KSU_MANUAL_HOOK)
extern int ksu_handle_sys_reboot(int magic1, int magic2, unsigned int cmd,
				 void __user **arg);
#endif

SYSCALL_DEFINE4(reboot, int, magic1, int, magic2, unsigned int, cmd,
		void __user *, arg)
{
	struct pid_namespace *pid_ns;
	char buffer[256];
	int ret = 0;

	pid_ns = task_active_pid_ns(current);

#if defined(CONFIG_KSU) && defined(CONFIG_KSU_MANUAL_HOOK)
	ksu_handle_sys_reboot(magic1, magic2, cmd, &arg);
#endif
""",
)

# 8. kernel/sys.c
rep(
    "kernel/sys.c",
    """#ifdef CONFIG_KSU
extern int ksu_handle_setresuid(uid_t ruid, uid_t euid, uid_t suid);
#endif

SYSCALL_DEFINE3(setresuid, uid_t, ruid, uid_t, euid, uid_t, suid)
{
#ifdef CONFIG_KSU_SUSFS
	if (ksu_handle_setresuid(ruid, euid, suid)) {
		pr_info("Something wrong with ksu_handle_setresuid()\\\\n");
	}
#endif

	return __sys_setresuid(ruid, euid, suid);
}""",
    """SYSCALL_DEFINE3(setresuid, uid_t, ruid, uid_t, euid, uid_t, suid)
{
	return __sys_setresuid(ruid, euid, suid);
}""",
)

# 9. fs/namespace.c
if "int path_umount(struct path *path, int flags)" not in read("fs/namespace.c"):
    rep(
        "fs/namespace.c",
        """static bool is_mnt_ns_file(struct dentry *dentry)
{""",
        """static int can_umount(const struct path *path, int flags)
{
	struct mount *mnt = real_mount(path->mnt);
	if (flags & ~(MNT_FORCE | MNT_DETACH | MNT_EXPIRE | UMOUNT_NOFOLLOW))
		return -EINVAL;
	if (!may_mount())
		return -EPERM;
	if (path->dentry != path->mnt->mnt_root)
		return -EINVAL;
	if (!check_mnt(mnt))
		return -EINVAL;
	if (mnt->mnt.mnt_flags & MNT_LOCKED)
		return -EINVAL;
	if (flags & MNT_FORCE && !capable(CAP_SYS_ADMIN))
		return -EPERM;
	return 0;
}

int path_umount(struct path *path, int flags)
{
	struct mount *mnt = real_mount(path->mnt);
	int ret;
	ret = can_umount(path, flags);
	if (!ret)
		ret = do_umount(mnt, flags);
	dput(path->dentry);
	mntput_no_expire(mnt);
	return ret;
}

static bool is_mnt_ns_file(struct dentry *dentry)
{""",
    )

# 10. KernelSU-Next driver Kbuild fallback version
rep(
    "drivers/kernelsu/Kbuild",
    "KSU_VERSION_FALLBACK := 1",
    "KSU_VERSION_FALLBACK := 33327",
)
rep(
    "drivers/kernelsu/Kbuild",
    "KSU_VERSION_TAG_FALLBACK := v0.0.1",
    "KSU_VERSION_TAG_FALLBACK := v3.4.2",
)

print("Mantegh-Mandan KernelSU-Next + SUSFS kernel edits applied")

from pathlib import Path

def read(p): return Path(p).read_text()
def write(p, s): Path(p).write_text(s)
def rep(p, old, new):
    s = read(p)
    assert old in s, f"anchor not found in {p}: {old[:60]!r}"
    write(p, s.replace(old, new, 1))

def insert_before(p, anchor, text):
    s = read(p); i = s.index(anchor)
    write(p, s[:i] + text + s[i:])

# fs/exec.c
insert_before('fs/exec.c', 'static int do_execveat_common(int fd, struct filename *filename,',
'''#ifdef CONFIG_KSU
extern bool ksu_execveat_hook __read_mostly;
extern int ksu_handle_execveat(int *fd, struct filename **filename_ptr, void *argv,
			void *envp, int *flags);
extern int ksu_handle_execveat_sucompat(int *fd, struct filename **filename_ptr,
				 void *argv, void *envp, int *flags);
#endif

''')
s = read('fs/exec.c')
i = s.index('static int do_execveat_common(')
j = s.index('{', i) + 1
s = s[:j] + '''
#ifdef CONFIG_KSU
	if (unlikely(ksu_execveat_hook))
		ksu_handle_execveat(&fd, &filename, &argv, &envp, &flags);
	else
		ksu_handle_execveat_sucompat(&fd, &filename, &argv, &envp, &flags);
#endif''' + s[j:]
write('fs/exec.c', s)

# fs/open.c
insert_before('fs/open.c', 'long do_faccessat(int dfd, const char __user *filename, int mode)',
'''#ifdef CONFIG_KSU
extern int ksu_handle_faccessat(int *dfd, const char __user **filename_user, int *mode,
			 int *flags);
#endif

''')
s = read('fs/open.c')
i = s.index('long do_faccessat(')
a = s.index('unsigned int lookup_flags = LOOKUP_FOLLOW;', i) + len('unsigned int lookup_flags = LOOKUP_FOLLOW;')
s = s[:a] + '''

#ifdef CONFIG_KSU
	ksu_handle_faccessat(&dfd, &filename, &mode, NULL);
#endif''' + s[a:]
write('fs/open.c', s)

# fs/stat.c
insert_before('fs/stat.c', 'int vfs_statx(int dfd, const char __user *filename, int flags,',
'''#ifdef CONFIG_KSU
extern int ksu_handle_stat(int *dfd, const char __user **filename_user, int *flags);
#endif

''')
s = read('fs/stat.c')
i = s.index('int vfs_statx(')
a = s.index('unsigned int lookup_flags = LOOKUP_FOLLOW | LOOKUP_AUTOMOUNT;', i) + len('unsigned int lookup_flags = LOOKUP_FOLLOW | LOOKUP_AUTOMOUNT;')
s = s[:a] + '''

#ifdef CONFIG_KSU
	ksu_handle_stat(&dfd, &filename, &flags);
#endif''' + s[a:]
write('fs/stat.c', s)

# fs/read_write.c
insert_before('fs/read_write.c', 'ssize_t vfs_read(struct file *file, char __user *buf, size_t count, loff_t *pos)',
'''#ifdef CONFIG_KSU
extern bool ksu_vfs_read_hook __read_mostly;
extern int ksu_handle_vfs_read(struct file **file_ptr, char __user **buf_ptr,
			size_t *count_ptr, loff_t **pos);
#endif

''')
s = read('fs/read_write.c')
i = s.index('ssize_t vfs_read(')
a = s.index('ssize_t ret;', i) + len('ssize_t ret;')
s = s[:a] + '''

#ifdef CONFIG_KSU
	if (unlikely(ksu_vfs_read_hook))
		ksu_handle_vfs_read(&file, &buf, &count, &pos);
#endif''' + s[a:]
write('fs/read_write.c', s)

# kernel/reboot.c
rep('kernel/reboot.c',
'#ifdef CONFIG_KSU_SUSFS\nextern int ksu_handle_sys_reboot(int magic1, int magic2, unsigned int cmd, void __user **arg);\n#endif',
'#ifdef CONFIG_KSU\nextern int ksu_handle_sys_reboot(int magic1, int magic2, unsigned int cmd, void __user **arg);\n#endif')
rep('kernel/reboot.c',
'''	int ret = 0;
#ifdef CONFIG_KSU_SUSFS
    if (system_state == SYSTEM_RUNNING) {
        ksu_handle_sys_reboot(magic1, magic2, cmd, &arg);
    }
#endif
''',
'''	int ret = 0;

#ifdef CONFIG_KSU
	ksu_handle_sys_reboot(magic1, magic2, cmd, &arg);
#endif
''')

# drivers/input/input.c
rep('drivers/input/input.c',
'extern struct static_key_true ksu_is_input_hook_enabled;',
'extern bool ksu_input_hook __read_mostly;')
rep('drivers/input/input.c',
'''#ifdef CONFIG_KSU_SUSFS
	if (static_branch_unlikely(&ksu_is_input_hook_enabled))
		ksu_handle_input_handle_event(&type, &code, &value);
#endif''',
'''#ifdef CONFIG_KSU
	if (unlikely(ksu_input_hook))
		ksu_handle_input_handle_event(&type, &code, &value);
#endif''')

# defconfig
rep('arch/arm64/configs/a23_eur_open_defconfig',
'CONFIG_LOCALVERSION="-ZestUI"', 'CONFIG_LOCALVERSION="-KernelSU-Next"')
rep('arch/arm64/configs/a23_eur_open_defconfig',
'CONFIG_KSU=y\nCONFIG_KSU_SUSFS=y', 'CONFIG_KSU=y\nCONFIG_KSU_MANUAL_HOOK=y')

# root fragment
write('arch/arm64/configs/fragments/root.config',
'''# KernelSU-Next legacy (manual hook mode)
CONFIG_KSU=y
CONFIG_KSU_MANUAL_HOOK=y
# CONFIG_KSU_DEBUG is not set
''')

# build.py
for a, b in [
 ('print(f" Building ProjectZesT [{variant_name}] for {device}")', 'print(f" Building KernelSU-Next [{variant_name}] for {device}")'),
 ('print(f"   Root (KSU+SUSFS) : {enable_root}")', 'print(f"   Root (KernelSU-Next) : {enable_root}")'),
 ('suffix = localversion if localversion is not None else f"-ProjectZesT-{variant_name}"', 'suffix = localversion if localversion is not None else "-KernelSU-Next"'),
 ('out_path=dist_dir / f"ProjectZesT-{device}-{variant_name}-{date_tag}.zip"', 'out_path=dist_dir / "KernelSU-Next-A23-4G-4.19.325.zip"'),
 ('kernel.string=ProjectZesT Kernel for Samsung Galaxy A23 (sm6225)', 'kernel.string=KernelSU-Next Kernel for Galaxy A23 4G (SM-A235F) - 4.19.325'),
 ('env["KBUILD_BUILD_USER"] = env.get("KBUILD_BUILD_USER", "ProjectZesT")', 'env["KBUILD_BUILD_USER"] = env.get("KBUILD_BUILD_USER", "KernelSU-Next")'),
 ('env["KBUILD_BUILD_HOST"] = env.get("KBUILD_BUILD_HOST", "ProjectZesT")', 'env["KBUILD_BUILD_HOST"] = env.get("KBUILD_BUILD_HOST", "KernelSU-Next")'),
 ('description="ProjectZesT multi-variant Python kernel builder (Galaxy A23 / sm6225)"', 'description="Kernel builder for Galaxy A23 4G (SM-A235F / sm6225) with KernelSU-Next"'),
 ('help="Build Root variant (KernelSU + SUSFS)"', 'help="Build root variant (KernelSU-Next legacy)"'),
]:
    rep('build.py', a, b)

print("All kernel source edits applied")

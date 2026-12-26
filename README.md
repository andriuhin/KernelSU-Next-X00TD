# LineageOS 24.0 Kernel (`KernelSU Next` + `SUSFS`) — `X00TD`

Automated GitHub Actions workflow for building custom **LineageOS 24.0** (Android 17, Linux `4.19`) kernels for **ASUS Zenfone Max Pro M1 (`X00TD`)** packaged with AnyKernel3.

Автоматический пайплайн GitHub Actions для сборки кастомных ядер **LineageOS 24.0** (Android 17, Linux `4.19`) для **ASUS Zenfone Max Pro M1 (`X00TD`)** с упаковкой в AnyKernel3.

---

## Features / Возможности
- **Daily Sync / Ежедневная синхронизация:** Tracks official LineageOS 24.0 `X00TD` builds and triggers rebuilds automatically / Отслеживает новые официальные сборки LineageOS 24.0 и автоматически запускает пересборку.
- **AOSP Clang:** Compiled with the official LineageOS 24.0 toolchain (`clang-r596125`, `LLVM=1 LLVM_IAS=1`) / Сборка официальным тулчейном AOSP Clang (`clang-r596125`).
- **Complete Release Bundle / Полный комплект в релизе:** Automatically attaches flashable AnyKernel3 `.zip` files, matching KernelSU Next Manager `.apk`, and compatible `susfs4ksu` module / Автоматически прикрепляет прошиваемые архивы AnyKernel3 `.zip`, совместимый менеджер `.apk` и модуль `susfs4ksu`.

## Disclaimer / Отказ от ответственности
Flash at your own risk. Always back up your current `boot` partition (`/dev/block/mmcblk0p12`) before flashing.

Прошивайте на свой страх и риск. Перед установкой обязательно сделайте резервную копию текущего раздела `boot` (`/dev/block/mmcblk0p12`).

# arkts-cli

独立 ArkTS CLI 目录，目标是脱离 `developtools/ace_ets2bundle/compiler` 原目录直接运行。
当前目录已收敛为 Linux x64 的可分发版本，支持直接执行 `npm pack`。

当前约束：

- 输入只支持纯非 UI `.ets`
- 诊断复用 `ace_ets2bundle/compiler` 的 `etsStandaloneChecker`
- `.abc` 生成使用随包的 `es2abc`
- `.abc` 运行使用随包的 `ark_js_vm`

示例：

```bash
node ./bin/arkts-cli.js \
  --input /abs/path/file.ets \
  --out-dir /abs/path/out
```

执行并查看运行结果：

```bash
node ./bin/arkts-cli.js \
  --input /abs/path/file.ets \
  --out-dir /abs/path/out \
  --run
```

输出：

- `Syntax Check: OK` 语法检查结果
- `out/build/*.ts` 和 `out/build/*.js` 中间产物
- `out/abc/*.abc` 字节码产物
- 传 `--run` 时输出 VM 运行结果

运行时布局：

- `runtime/compiler`：ArkTS 诊断与源码转换依赖
- `runtime/ark/es2abc/<platform>/bin/es2abc[.exe]`：随包字节码编译器
- `runtime/ark/es2abc/<platform>/lib`：`es2abc` 依赖的共享库（如需要）
- `runtime/ark/jsvm/<platform>/bin/ark_js_vm[.exe]`：随包 VM 可执行文件
- `runtime/ark/jsvm/<platform>/lib`：`ark_js_vm` 依赖共享库和 `stub.an`
- `runtime/ark/jsvm/<platform>/data`：ICU data 文件

说明：

- `arkts-cli` 运行时只查找包内相对路径，不依赖源码树下的 `out/.../es2abc`
- `arkts-cli` 运行 `--run` 时只查找包内相对路径，不依赖源码树下的 `out/.../ark_js_vm`、`stub.an` 或 ICU data
- Linux 平台默认查找 `runtime/ark/es2abc/linux/bin/es2abc`
- Linux 平台默认查找 `runtime/ark/jsvm/linux/bin/ark_js_vm`
- 当前 `package.json` 已限制 `npm pack` 只发布 `bin/`、`runtime/` 和本 README
- 可用 `script/package_es2abc.sh /abs/path/to/es2abc [/abs/path/to/lib-dir]` 将已编译产物打进包内
- 可用 `script/package_ark_js_vm.sh /abs/path/to/ark_js_vm /abs/path/to/lib-dir /abs/path/to/stub.an /abs/path/to/icu-data-dir` 将 VM 产物打进包内
- 根目录 `script/` 仅用于维护和重新打包运行时，不属于 npm 分发内容

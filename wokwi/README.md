# 8-bit ALU and Accumulator / 8 位 ALU 与累加器

作者：Chen Guofan。第二个 Tiny Tapeout GF 26g 项目，目标为 1×1 tile。

此演示使用与 GitHub 流片设计相同的 Verilog 核心，不是单独的行为模拟。
GitHub: https://github.com/cguofan2001-lgtm/tt-template-copy

## 操作方法

1. 点击绿色运行按钮。RESET 滑动开关拨到左侧，按一次 STEP；再拨到右侧释放复位。
2. DATA 开关设置 8 位输入。编号 1 是最低位 D0，编号 8 是最高位 D7；拨向 ON 表示 1。
3. CONTROL 开关 1、2 是 CMD0、CMD1；3、4、5 是 OP0、OP1、OP2；6 是 ACC；7、8 是 VIEW0、VIEW1。
4. 改好开关后按 STEP（或 S 键）一次，执行一个时钟周期。

CMD: 0 保持 / 1 装载 A / 2 装载 B / 3 执行。
OP: 0 ADD / 1 SUB / 2 AND / 3 OR / 4 XOR / 5 NOT / 6 左移一位 / 7 逻辑右移一位。
ACC=0 使用 A；ACC=1 使用上一次结果作左操作数。
VIEW: 0 结果 / 1 A / 2 B / 3 标志。切换 VIEW 不需要按 STEP。
LED R0 是最低位，R7 是最高位。标志显示为 0000VNZC：进位、零、负数、有符号溢出。
减法 C=1 表示无借位。逻辑操作清 C/V；移位 C 为移出的位，V=0。

## 演示 127 + 1，再累加

- DATA=127（开关 1–7 ON），CONTROL=1（仅开关 1 ON），STEP：A=127。
- DATA=1（仅开关 1 ON），CONTROL=2（仅开关 2 ON），STEP：B=1。
- CONTROL=3（开关 1、2 ON），STEP：结果=128，只有 R7 亮。
- CONTROL=192（开关 7、8 ON）：标志=12，R2、R3 亮，即 N/V。
- CONTROL=35（开关 1、2、6 ON），STEP：结果=129，R7、R0 亮。
- CONTROL=0：保持结果。复位和执行均只在 STEP 的上升沿生效。

输入没有硬件去抖或异步同步器。真实芯片应使用同步主机或干净的单步时钟。
此页面演示通过不代表已经完成流片、制造或硅片验证。

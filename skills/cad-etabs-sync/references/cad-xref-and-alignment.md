# CAD–ETABS 几何解析与外部参照校对技术口径

导出与校对按需任选，不是串行前置步骤。使用离线 E2K 或 `.$et`、目标楼层和不重名的输出路径。无 Core Console 时出图降级为 DXF；读取 DWG 仍需可用的转换环境。

### 离线墙柱平面 DWG 导出与含外参 CAD 墙肢校对叠图 <!-- workflow:cad-wall-plan-sync -->

- `etabs_export_story_wall_plan`：按楼层导出墙柱及墙肢平面，默认输出至源模型目录。
- `etabs_compare_cad_wall_plan`：直接传宿主图，递归处理只读 XREF 与多级 XCLIP，核对配准及去云线结果，按容差（默认 50 mm）逐肢校对并输出差异报告与分层叠图。

### 离线楼板厚度/开洞平面 DWG 导出与 CAD 校对叠图 <!-- workflow:cad-slab-plan-sync -->

- `etabs_export_story_slab_plan`：按板厚分色填充并标注开洞。
- `etabs_compare_cad_slab_plan`：核对含外参图纸上的洞口缺失、多余、偏移与 S150、THK200 等板厚标注，输出叠图和 JSON 报告。板厚差不等于板面高差。

### 离线梁平面 DWG 导出与 CAD 梁位/截面校对叠图 <!-- workflow:cad-beam-plan-sync -->

- `etabs_export_story_beam_plan`：导出双线梁宽及截面标注平面。
- `etabs_compare_cad_beam_plan`：检查宿主图和嵌套外参内的梁线图层、梁位、梁宽与 B300x700、300x600 等截面标注，核实方向与归属，输出叠图和 JSON 报告。

## 1. ETABS E2K / `.$et` 几何提取口径

- **单位自动换算**：从 `$ CONTROLS` 读取 `UNITS "<force>" "<len>" "<temp>"`，统一将长度单位（`M` / `MM` / `CM` / `FT` / `IN`）换算为 **`mm`**，保留 ETABS 全局坐标原点 `(0, 0)`。
- **剪力墙（`PANEL`）顶节点取值**：ETABS 墙面壳连接格式为 `AREA "<id>" PANEL 4 "<p1>" "<p2>" "<p3>" "<p4>" s1 s2 s3 s4`，其中 `s=1` 为下层底节点、`s=0` 为本层顶节点。对于顶底略有错位的墙段，平面图严格取 `soff == 0` 的两个顶节点并输出偏移警告；带 `SPANDREL` 属性的墙壳按虚线墙连梁（`S-WALL-SPANDREL`）绘制，不与竖向墙体混淆填充。
- **转角合并（`build_wall_union`）**：正交交汇端按相交垂直墙最大半墙厚 `max(t_j / 2)` 延伸后经 `shapely.ops.unary_union` 合并，保证 L/T/十 形墙角外包线连续且无角部缺口。
- **框架柱局部轴**：矩形截面 `FRAMESECTION ... D <d> B <b>` 在默认 `ANG=0` 时 `D` 沿全局 X（Local 2）、`B` 沿全局 Y（Local 3），非零 `ANG` 按平面旋转。
- **楼板厚度与开洞（`SLAB` / `OPENING`）**：从 `$ SLAB PROPERTIES` 等段的 `SHELLPROP` 提取板厚，按板厚分色填充并绘制洞口对角叉；CAD 楼板校对默认匹配 `["S-SLAB*", "S-OPEN*", "S-THIN", "S-NUMS", "*S-BDER"]` 5 类图层及 `S150` / `THK200` / `H=120` 等厚度标注文字，支持开洞缺失/多余/偏移与板厚差异（默认 `thickness_tolerance_mm = 5.0`）核对。
- **CAD 边界仅供展示**：`*S-BDER` 闭合多段线按 CAD 坐标画到 `CMP-CAD-DROP`，不参与洞口识别和自动配准。`cad_drop_zones` 的 `drop_mm` 是边界内首个匹配数字标注的绝对值（无则 `null`），不是已核实的高差。板厚分区和标高是不同信息，不按最大板厚差推断降板。
- **梁位与梁截面（`LINE`）**：导出双线梁宽与截面文字标注；CAD 梁校对默认匹配 `S-BEAM*` 图层梁边线及 `B300x700` / `300x600` 截面文字，支持 `concrete_only=True` 过滤与截面尺寸差异（默认 `section_tolerance_mm = 5.0`）核对。

## 2. CAD 嵌套 XREF 与多级 `XCLIP` 处理

- **只读隔离原则**：不改写原图或外部参照。DXF 直接读取；DWG 复制到系统临时目录后由 `accoreconsole.exe` 转为 DXF。使用旧版 Core Console 时，应将系统临时目录设为本地纯 ASCII 路径。模型位于共享目录时，建议显式指定本地新成果路径。
- **嵌套仿射与裁剪链**：沿 `INSERT` 递归展开（最大深度 6 层），以标准 2D 仿射矩阵 `parent @ child` 叠加各层非零插入点、旋转与非均匀缩放；对 `ACAD_FILTER/SPATIAL_FILTER` 优先调用 `ezdxf.xclip.XClip(insert).get_wcs_clipping_path()` 获取包含 `inverse_insert_matrix`、2 顶点矩形裁剪与反向裁剪（`is_inverted_clip`）的精确边界后再叠加父级仿射变换，优先保留宿主层修改并剔除重复图元，同时尊重 `*|layer` 在宿主图中的开关/冻结状态。
- **去云线规则**：默认 `include_revclouds=False`，自动忽略 `G-Rvcd*` 修改云线与文字提示，保持叠图版面清爽。

## 3. 校对阈值与降级机制

- **默认容差**：`tolerance_mm = 50.0`（可调），`|\Delta L| < 50\text{ mm}` 且 `|\Delta t| < 50\text{ mm}` 的微差归入一致清单。
- **多区微调偏移识别**：若不同区域独立墙柱相对偏移极差 `> 100 mm`，仍按独立外包尺寸比对，并在 `warnings` 明确提示局部轴线存在调整。
- **输出降级**：请求 DWG 但未找到 `accoreconsole.exe`、转换失败或文件头异常时，另存 `.dxf`，标明 `format: "dxf"` 与 `fallback_reason`。回读审计状态单列 `audit_ok`。DWG 输入仍需 Core Console；已是 DXF 的输入可直接读取。路径冲突会报错，不以降级绕开，也不覆盖旧文件。

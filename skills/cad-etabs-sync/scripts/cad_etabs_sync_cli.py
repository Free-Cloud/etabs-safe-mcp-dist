"""Offline CAD–ETABS plan export, comparison and XREF inspection."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path


def _bootstrap_repo() -> Path:
    candidates: list[Path] = []
    env_repo = os.environ.get("ETABS_SAFE_MCP_REPO", "").strip()
    if env_repo:
        candidates.append(Path(env_repo))
    here = Path(__file__).resolve()
    candidates.extend(here.parents)
    candidates.append(Path.cwd())
    candidates.extend(Path.cwd().parents)
    for cand in candidates:
        if (cand / "etabs_mcp" / "cad_sync.py").is_file():
            if str(cand) not in sys.path:
                sys.path.insert(0, str(cand))
            return cand
    raise RuntimeError("未找到 etabs_mcp/cad_sync.py，请设置 ETABS_SAFE_MCP_REPO 或 PYTHONPATH。")


def main() -> int:
    _bootstrap_repo()
    from etabs_mcp.cad_sync import (
        _check_new_output, _new_output, compare_cad_wall_plan, export_story_wall_plan, inspect_cad_xrefs,
    )
    from etabs_mcp.cad_sync_members import (
        compare_cad_beam_plan, compare_cad_slab_plan, export_story_beam_plan, export_story_slab_plan,
    )

    parser = argparse.ArgumentParser(description="CAD-ETABS 离线墙柱/梁/楼板开洞平面导出与校对工具")
    sub = parser.add_subparsers(required=True)

    def command(name, handler, help_text):
        p = sub.add_parser(name, help=help_text)
        p.set_defaults(handler=handler)
        p.add_argument("--accoreconsole", dest="accoreconsole_path", default="", help="指定 accoreconsole.exe 路径")
        p.add_argument("--output", help="另存完整结果 JSON（仅新文件；省略时输出至 stdout）")
        if not name.startswith("export-"):
            p.add_argument("--cad", dest="cad_path", required=True, help="CAD 宿主图 DWG 或 DXF 路径")
        if name == "inspect-xrefs":
            return p
        p.add_argument("--source", dest="source_path", required=True, help="ETABS .e2k / .$et / .edb 文件路径")
        p.add_argument("--story", required=True, help="目标楼层名（如 6F）")
        p.add_argument("--no-preview", dest="render_preview", action="store_false", help="跳过 PNG 预览图渲染")
        if name.startswith("export-"):
            p.add_argument("--dwg-out", dest="output_path", default="", help="新图纸路径（.dwg 或 .dxf，默认模型目录）")
        else:
            p.add_argument("--overlay-out", dest="output_overlay_path", default="", help="新叠图路径（.dwg 或 .dxf，默认模型目录）")
            p.add_argument("--wall-layers", nargs="+", help="CAD 墙柱图层，默认 S-WALL")
            p.add_argument("--tolerance-mm", type=float, default=50.0, help="几何容差(mm)，默认 50")
            p.add_argument("--dx", type=float, help="手动指定 CAD->ETABS X 平移量(mm)")
            p.add_argument("--dy", type=float, help="手动指定 CAD->ETABS Y 平移量(mm)")
            p.add_argument("--include-revclouds", action="store_true", help="保留原图 G-Rvcd* 修改云线")
        return p

    command("export-plan", export_story_wall_plan, "导出指定楼层墙柱/墙肢平面图")
    command("compare-walls", compare_cad_wall_plan, "校对 CAD 与 ETABS 楼层墙肢并出叠图")
    command("export-slab", export_story_slab_plan, "导出指定楼层楼板厚度分区与开洞平面图")
    slab = command("compare-slabs", compare_cad_slab_plan, "校对 CAD 楼板厚度标注与开洞并出叠图")
    slab.add_argument("--slab-layers", nargs="+", help="CAD 楼板/开洞图层及仅供展示的 *S-BDER 边界")
    slab.add_argument("--thickness-tolerance-mm", type=float, default=5.0, help="板厚标注容差(mm)，默认 5")
    command("export-beam", export_story_beam_plan, "导出指定楼层梁平面布置图")
    beam = command("compare-beams", compare_cad_beam_plan, "校对 CAD 梁位/梁宽与截面文字并出叠图")
    beam.add_argument("--beam-layers", nargs="+", help="CAD 梁图层，默认 S-BEAM*")
    beam.add_argument("--section-tolerance-mm", type=float, default=5.0, help="截面文字 b/h 容差(mm)，默认 5")
    command("inspect-xrefs", inspect_cad_xrefs, "只读检查外部参照树与 XCLIP 裁剪")

    options = vars(parser.parse_args())
    handler = options.pop("handler")
    output = options.pop("output")
    try:
        if output is None:
            print(json.dumps(handler(**options), ensure_ascii=False, indent=2))
        else:
            # Reserve before dispatch so even auto-named reports and previews see a collision.
            path = Path(output).expanduser().absolute()
            _check_new_output(path)
            with _new_output(path) as stream:
                result = handler(**options)
                stream.write(json.dumps(result, ensure_ascii=False, indent=2).encode("utf-8"))
            print(f"Success! Result JSON written to: {path}")
        return 0
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

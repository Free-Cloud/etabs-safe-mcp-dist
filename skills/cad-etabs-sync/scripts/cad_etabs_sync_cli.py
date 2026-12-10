"""CLI wrapper for cad-etabs-sync (offline E2K/DXF/DWG wall plan export & XREF audit)."""

from __future__ import annotations

import argparse
import json
import sys
import os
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
    from etabs_mcp.cad_sync import compare_cad_wall_plan, export_story_wall_plan, inspect_cad_xrefs

    parser = argparse.ArgumentParser(description="CAD-ETABS 离线墙柱平面导出与墙肢校对工具")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_exp = sub.add_parser("export-plan", help="导出指定楼层墙柱/墙肢平面图 DWG/DXF")
    p_exp.add_argument("--source", required=True, help="ETABS .e2k / .$et / .edb 文件路径")
    p_exp.add_argument("--story", required=True, help="目标楼层名（如 6F、39MF）")
    p_exp.add_argument("--dwg-out", default="", help="输出 DWG 路径（留空则写源 E2K 同目录）")
    p_exp.add_argument("--no-preview", action="store_true", help="跳过 PNG 预览图渲染")
    p_exp.add_argument("--accoreconsole", default="", help="指定 accoreconsole.exe 路径")
    p_exp.add_argument("--output", required=True, help="输出结果摘要 JSON 文件路径")

    p_cmp = sub.add_parser("compare-walls", help="校对 CAD 图纸(含嵌套XREF)与 ETABS 楼层墙肢并出叠图")
    p_cmp.add_argument("--source", required=True, help="ETABS .e2k / .$et / .edb 文件路径")
    p_cmp.add_argument("--story", required=True, help="目标楼层名（如 6F）")
    p_cmp.add_argument("--cad", required=True, help="CAD 宿主图 DWG 或 DXF 路径")
    p_cmp.add_argument("--overlay-out", default="", help="叠图 DWG 输出路径（留空则写源 E2K 同目录）")
    p_cmp.add_argument("--wall-layers", nargs="+", default=["S-WALL"], help="CAD 墙柱图层名列表，默认 S-WALL")
    p_cmp.add_argument("--tolerance-mm", type=float, default=50.0, help="长度/墙厚差异告警阈值(mm)，默认 50")
    p_cmp.add_argument("--dx", type=float, default=None, help="手动指定 CAD->ETABS X 平移量(mm)")
    p_cmp.add_argument("--dy", type=float, default=None, help="手动指定 CAD->ETABS Y 平移量(mm)")
    p_cmp.add_argument("--include-revclouds", action="store_true", help="保留原图 G-Rvcd* 修改云线（默认去掉）")
    p_cmp.add_argument("--no-preview", action="store_true", help="跳过 PNG 预览图渲染")
    p_cmp.add_argument("--accoreconsole", default="", help="指定 accoreconsole.exe 路径")
    p_cmp.add_argument("--output", required=True, help="输出校对结果摘要 JSON 文件路径")

    p_xref = sub.add_parser("inspect-xrefs", help="只读检查 DWG 外部参照树与 XCLIP 裁剪")
    p_xref.add_argument("--cad", required=True, help="CAD DWG 路径")
    p_xref.add_argument("--accoreconsole", default="", help="指定 accoreconsole.exe 路径")
    p_xref.add_argument("--output", required=True, help="输出 XREF 树 JSON 文件路径")

    args = parser.parse_args()
    try:
        if args.cmd == "export-plan":
            res = export_story_wall_plan(
                source_path=args.source,
                story=args.story,
                output_path=args.dwg_out,
                render_preview=not args.no_preview,
                accoreconsole_path=args.accoreconsole,
            )
        elif args.cmd == "compare-walls":
            res = compare_cad_wall_plan(
                source_path=args.source,
                story=args.story,
                cad_path=args.cad,
                output_overlay_path=args.overlay_out,
                wall_layers=args.wall_layers,
                tolerance_mm=args.tolerance_mm,
                dx=args.dx,
                dy=args.dy,
                include_revclouds=args.include_revclouds,
                render_preview=not args.no_preview,
                accoreconsole_path=args.accoreconsole,
            )
        else:
            res = inspect_cad_xrefs(cad_path=args.cad, accoreconsole_path=args.accoreconsole)

        out_p = Path(args.output).expanduser().resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Success! Result JSON written to: {out_p}")
        return 0
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

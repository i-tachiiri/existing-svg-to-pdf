#!/usr/bin/env python3
"""SVGファイルをPDFに変換するバッチ処理ツール."""

import logging
import re
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from reportlab.pdfgen import canvas
from svglib.svglib import svg2rlg  # type: ignore


def setup_logging() -> None:
    """ログ設定を初期化."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[logging.StreamHandler()],
    )


def parse_svg_filename(filename: str) -> Optional[Tuple[str, int, str]]:
    """SVGファイル名をパースしてプリント名、番号、カテゴリを取得.

    Args:
        filename: SVGファイル名

    Returns:
        (プリント名, 番号, カテゴリ) のタプル、パースに失敗した場合はNone
    """
    pattern = r"^(.+)-(\d+)-(問題|回答)\.svg$"
    match = re.match(pattern, filename)

    if not match:
        return None

    print_name, number_str, category = match.groups()
    return print_name, int(number_str), category


def group_svg_files(svg_dir: Path) -> Dict[Tuple[str, str], List[Tuple[int, Path]]]:
    """SVGファイルをプリント名とカテゴリでグループ化.

    Args:
        svg_dir: SVGファイルが格納されているディレクトリ

    Returns:
        {(プリント名, カテゴリ): [(番号, ファイルパス), ...]} の辞書
    """
    logger = logging.getLogger(__name__)
    groups: Dict[Tuple[str, str], List[Tuple[int, Path]]] = defaultdict(list)

    for svg_file in svg_dir.glob("*.svg"):
        parsed = parse_svg_filename(svg_file.name)
        if parsed is None:
            logger.warning(f"ファイル名の形式が不正です: {svg_file.name}")
            continue

        print_name, number, category = parsed
        groups[(print_name, category)].append((number, svg_file))

    # 各グループ内で番号順にソート
    for group_files in groups.values():
        group_files.sort(key=lambda x: x[0])

    logger.info(f"発見されたグループ数: {len(groups)}")
    for (print_name, category), files in groups.items():
        logger.info(f"  {print_name}-{category}: {len(files)}ファイル")

    return groups


def convert_svg_to_pdf(svg_files: List[Tuple[int, Path]], output_path: Path) -> bool:
    """SVGファイルリストを1つのPDFに変換.

    Args:
        svg_files: [(番号, SVGファイルパス), ...] のリスト（番号順ソート済み）
        output_path: 出力PDFファイルパス

    Returns:
        変換成功時True、失敗時False
    """
    logger = logging.getLogger(__name__)

    try:
        # PDFキャンバスを作成
        c = canvas.Canvas(str(output_path))

        for number, svg_file in svg_files:
            try:
                # SVGをReportLabの描画オブジェクトに変換
                drawing = svg2rlg(str(svg_file))
                if drawing is None:
                    logger.warning(f"SVGの描画に失敗: {svg_file.name}")
                    continue

                # A4サイズでページを作成
                page_width, page_height = 595.276, 841.890  # A4サイズ（ポイント単位）

                # SVGのサイズを取得してスケーリング
                svg_width = drawing.width
                svg_height = drawing.height

                if svg_width > 0 and svg_height > 0:
                    # A4に収まるようにスケーリング
                    scale_x = page_width / svg_width
                    scale_y = page_height / svg_height
                    scale = min(scale_x, scale_y) * 0.9  # 90%のマージンを確保

                    # 中央揃えで配置
                    x = (page_width - svg_width * scale) / 2
                    y = (page_height - svg_height * scale) / 2

                    # 描画をキャンバスに追加
                    c.saveState()
                    c.translate(x, y)
                    c.scale(scale, scale)
                    drawing.wrap(svg_width, svg_height)
                    drawing.drawOn(c, 0, 0)
                    c.restoreState()

                c.showPage()  # 次のページへ

            except Exception:
                logger.exception(f"SVGファイルの処理に失敗: {svg_file.name}")
                continue

        c.save()
        logger.info(f"PDF作成完了: {output_path}")
        return True

    except Exception:
        logger.exception(f"PDF作成に失敗: {output_path}")
        return False


def process_all_groups(
    groups: Dict[Tuple[str, str], List[Tuple[int, Path]]],
    output_dir: Path,
    test_mode: bool = False,
) -> None:
    """全グループをPDFに変換.

    Args:
        groups: グループ化されたSVGファイル
        output_dir: 出力ディレクトリ
        test_mode: Trueの場合、最初の2グループのみ処理
    """
    logger = logging.getLogger(__name__)

    # 出力ディレクトリを作成
    output_dir.mkdir(parents=True, exist_ok=True)

    groups_to_process = list(groups.items())
    if test_mode:
        groups_to_process = groups_to_process[:2]
        logger.info("テストモード: 最初の2グループのみ処理します")

    success_count = 0
    total_count = len(groups_to_process)

    for (print_name, category), svg_files in groups_to_process:
        output_filename = f"{print_name}-{category}.pdf"
        output_path = output_dir / output_filename

        logger.info(f"処理中: {output_filename} ({len(svg_files)}ページ)")

        if convert_svg_to_pdf(svg_files, output_path):
            success_count += 1
        else:
            logger.error(f"変換失敗: {output_filename}")

    logger.info(f"処理完了: {success_count}/{total_count} のPDFを作成しました")


def main() -> None:
    """メイン処理."""
    setup_logging()
    logger = logging.getLogger(__name__)

    # ディレクトリパスを設定
    base_dir = Path(__file__).parent.parent
    svg_dir = base_dir / "src" / "svg"
    pdf_dir = base_dir / "src" / "pdf"

    if not svg_dir.exists():
        logger.error(f"SVGディレクトリが見つかりません: {svg_dir}")
        return

    logger.info(f"SVGディレクトリ: {svg_dir}")
    logger.info(f"PDFディレクトリ: {pdf_dir}")

    # SVGファイルをグループ化
    groups = group_svg_files(svg_dir)

    if not groups:
        logger.warning("処理対象のSVGファイルが見つかりませんでした")
        return

    # テストモードで実行するかユーザーに確認
    print("\n実行モードを選択してください:")
    print("1. テストモード（最初の2グループのみ）")
    print("2. 全ファイル処理")

    while True:
        choice = input("選択 (1 または 2): ").strip()
        if choice in ["1", "2"]:
            break
        print("1 または 2 を入力してください")

    test_mode = choice == "1"

    # PDF変換を実行
    process_all_groups(groups, pdf_dir, test_mode)


if __name__ == "__main__":
    main()

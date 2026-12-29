"""Creates 3 made-up design documents in the docs folder."""
from pathlib import Path

from docx import Document
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.platypus import Paragraph, SimpleDocTemplate

DOCS = Path("docs")

# Each item is (heading, content). A list of rows becomes a table.
LOGIN = [
    ("1. 概要", "本書は、ホテル予約システムのログイン機能（SCR-001）の設計を説明する。対象は会員と管理者である。"),
    ("2. 画面項目", [
        ["項目名", "型", "必須", "最大文字数"],
        ["メールアドレス", "文字列", "必須", "254"],
        ["パスワード", "文字列", "必須", "64"],
        ["ログイン状態を保持", "チェックボックス", "任意", "-"],
    ]),
    ("3. パスワードの規則", "パスワードは10文字以上とし、英字と数字を両方含めること。過去3回に使用したパスワードは設定できない。"),
    ("4. アカウントロック", "パスワードを5回連続で間違えた場合、アカウントを30分間ロックする。管理者は管理画面（SCR-090）からロックを解除できる。"),
    ("5. セッション", "ログイン後、60分間操作がない場合は自動的にログアウトする。「ログイン状態を保持」を選択した場合は、14日間ログイン状態を維持する。"),
]

BOOKING = [
    ("1. 概要", "本書は、予約APIの設計を説明する。予約の登録、照会、取消を提供する。"),
    ("2. エンドポイント一覧", [
        ["API ID", "メソッド", "パス", "説明"],
        ["API-101", "GET", "/availability", "空室を検索する"],
        ["API-102", "POST", "/bookings", "予約を登録する"],
        ["API-103", "DELETE", "/bookings/{id}", "予約を取り消す"],
    ]),
    ("3. 予約登録の入力チェック", "宿泊数は1泊以上10泊以下とする。チェックイン日に過去の日付は指定できない。人数が部屋の定員を超える場合はエラーとする。"),
    ("4. エラーコード", [
        ["コード", "HTTPステータス", "内容"],
        ["E-201", "400", "入力値が正しくない"],
        ["E-202", "404", "部屋または予約が見つからない"],
        ["E-203", "409", "指定した日付はすでに予約されている"],
    ]),
    ("5. 二重予約の防止", "同じ部屋で宿泊期間が重なる予約は登録できない。チェックアウト日と次の予約のチェックイン日が同じ場合は、重なりとみなさない。"),
]

OPERATION = [
    ("1. 概要", "本書は、ホテル予約システムの運用方法を説明する。対象は運用担当者である。"),
    ("2. バックアップ", "データベースのバックアップは毎日午前2時に取得し、30日間保管する。毎月1日に取得したバックアップは1年間保管する。"),
    ("3. 監視", "CPU使用率が80%を5分間超えた場合、運用担当者にメールで通知する。APIの応答時間が3秒を超えた場合も通知する。"),
    ("4. 定期メンテナンス", "毎月第3水曜日の午前1時から午前4時まで、システムを停止する。停止の7日前までに、利用者へお知らせを表示する。"),
    ("5. 障害時の連絡", "重大な障害が発生した場合は、15分以内に運用責任者へ電話で連絡する。軽微な障害は、翌営業日までにチケットを登録する。"),
]


def make_docx(name: str, sections: list) -> None:
    document = Document()
    for heading, content in sections:
        document.add_heading(heading, level=1)
        if isinstance(content, str):
            document.add_paragraph(content)
        else:
            table = document.add_table(rows=0, cols=len(content[0]), style="Table Grid")
            for row in content:
                for cell, value in zip(table.add_row().cells, row):
                    cell.text = value
    document.save(DOCS / name)


def make_pdf(name: str, sections: list) -> None:
    pdfmetrics.registerFont(UnicodeCIDFont("HeiseiKakuGo-W5"))
    title = ParagraphStyle("title", fontName="HeiseiKakuGo-W5", fontSize=14, leading=30)
    body = ParagraphStyle("body", fontName="HeiseiKakuGo-W5", fontSize=10, leading=18, wordWrap="CJK")
    parts = []
    for heading, content in sections:
        parts += [Paragraph(heading, title), Paragraph(content, body)]
    SimpleDocTemplate(str(DOCS / name), pagesize=A4).build(parts)


DOCS.mkdir(exist_ok=True)
make_docx("ログイン設計書.docx", LOGIN)
make_docx("予約API設計書.docx", BOOKING)
make_pdf("運用設計書.pdf", OPERATION)
print("Created:", *sorted(path.name for path in DOCS.iterdir()))
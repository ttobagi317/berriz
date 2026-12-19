"""GitHub Actions용: 한 번 확인하고 재입고면 메일 발송 후 종료"""
import os
import smtplib
from email.message import EmailMessage

from playwright.sync_api import sync_playwright

URL = "https://shop.berriz.in/ko/product/?productId=412203053125248"
SOLD_OUT_TEXTS = ["sold out", "품절"]


def is_in_stock(page) -> bool:
    page.goto(URL, wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(2000)
    body = page.inner_text("body").lower()
    if len(body) < 200:
        raise RuntimeError("페이지 로딩 이상")
    return not any(t in body for t in SOLD_OUT_TEXTS)


def send_mail():
    msg = EmailMessage()
    msg["Subject"] = "[재입고] Berriz 상품이 구매 가능해졌어요"
    msg["From"] = os.environ["GMAIL_USER"]
    msg["To"] = os.environ["ALERT_TO"]
    msg.set_content(f"재입고 감지: {URL}")
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as s:
        s.login(os.environ["GMAIL_USER"], os.environ["GMAIL_APP_PW"])
        s.send_message(msg)


with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    if is_in_stock(page):
        send_mail()
        print("재입고 감지, 메일 발송 완료")
    else:
        print("아직 품절")
    browser.close()

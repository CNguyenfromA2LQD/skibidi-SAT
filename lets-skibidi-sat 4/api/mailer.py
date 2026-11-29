"""
Module gửi email kết quả bài thi (tùy chọn) qua SMTP cho let's skibidi SAT.
"""
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Any, Dict

import config


def build_result_email_html(
    user_name: str,
    exam_title: str,
    exam_type: str,
    score_display: str,
    correct_count: int,
    total_questions: int,
    report: Dict[str, Any],
) -> str:
    wrong_rows = ""
    for w in report.get("wrong_items", []):
        wrong_rows += (
            f"<li><strong>Q{w['question_number']} ({w['skill']}):</strong> "
            f"Bạn chọn <code>{w['user_answer']}</code> | Đáp án đúng: <code>{w['correct_answer']}</code><br/>"
            f"<em>Giải thích:</em> {w['explanation']}</li>"
        )
    if not wrong_rows:
        wrong_rows = "<li>Xuất sắc! Bạn không mắc lỗi sai nào ở phần trắc nghiệm.</li>"

    strength_rows = "".join(f"<li>{s}</li>" for s in report.get("strengths", []))

    return f"""
    <html>
      <body style="font-family: Arial, sans-serif; color: #1e293b; line-height: 1.6;">
        <div style="max-width: 640px; margin: 0 auto; border: 1px solid #e2e8f0; border-radius: 12px; padding: 24px;">
          <h2 style="color: #4f46e5; margin-top: 0;">let's skibidi SAT — Kết quả {exam_type}</h2>
          <p>Xin chào <strong>{user_name}</strong>,</p>
          <p>Kết quả bài thi <strong>{exam_title}</strong> của bạn:</p>
          <div style="background: #f8fafc; padding: 16px; border-radius: 8px; margin: 16px 0;">
            <p style="margin: 0; font-size: 20px;"><strong>Điểm số: {score_display}</strong></p>
            <p style="margin: 4px 0 0;">Số câu đúng: {correct_count}/{total_questions}</p>
          </div>
          <h3>Nhận xét tổng quan</h3>
          <p>{report.get('summary', '')}</p>
          <h3>Phần bạn đã làm tốt</h3>
          <ul>{strength_rows}</ul>
          <h3>Phân tích lỗi sai</h3>
          <ul>{wrong_rows}</ul>
          <p style="font-size: 12px; color: #64748b; margin-top: 24px;">
            Gửi tự động từ hệ thống let's skibidi SAT.
          </p>
        </div>
      </body>
    </html>
    """


def send_result_email(
    to_email: str,
    user_name: str,
    exam_title: str,
    exam_type: str,
    score_display: str,
    correct_count: int,
    total_questions: int,
    report: Dict[str, Any],
) -> bool:
    if not config.SMTP_USER or not config.SMTP_PASSWORD:
        return False

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"[let's skibidi SAT] Kết quả {exam_type}: {score_display} - {exam_title}"
    msg["From"] = f"{config.SMTP_FROM_NAME} <{config.SMTP_USER}>"
    msg["To"] = to_email

    html_body = build_result_email_html(
        user_name, exam_title, exam_type, score_display, correct_count, total_questions, report
    )
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    try:
        with smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT, timeout=15) as server:
            server.starttls()
            server.login(config.SMTP_USER, config.SMTP_PASSWORD)
            server.sendmail(config.SMTP_USER, [to_email], msg.as_string())
        return True
    except Exception:
        return False

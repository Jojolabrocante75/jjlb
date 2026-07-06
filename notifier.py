"""Envoi de l'email récapitulatif des bonnes affaires détectées."""

import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


def _build_html(deals: list[dict]) -> str:
    rows = []
    for d in deals:
        discount_pct = round((1 - d["price"] / d["reference_price_eur"]) * 100)
        rows.append(
            f"""
            <tr>
              <td><img src="{d['photo_url']}" width="120"></td>
              <td>
                <b>{d['title']}</b><br>
                Modèle détecté : {d['match']} (confiance {d['confidence']:.0%})<br>
                Prix annonce : <b>{d['price']} €</b> vs prix référence {d['reference_price_eur']} €
                (-{discount_pct}%)<br>
                <a href="{d['url']}">Voir l'annonce</a>
              </td>
            </tr>
            """
        )
    return f"""
    <html><body>
    <h2>🎯 {len(deals)} bonne(s) affaire(s) détectée(s)</h2>
    <table border="1" cellpadding="8" cellspacing="0">
    {''.join(rows)}
    </table>
    </body></html>
    """


def send_deal_alert(deals: list[dict], email_config: dict) -> None:
    if not deals:
        return

    password = os.environ.get(email_config["password_env_var"])
    if not password:
        raise RuntimeError(
            f"Variable d'environnement {email_config['password_env_var']} non définie."
        )

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"[LBC Bot] {len(deals)} bonne(s) affaire(s) détectée(s)"
    msg["From"] = email_config["sender"]
    msg["To"] = email_config["recipient"]
    msg.attach(MIMEText(_build_html(deals), "html"))

    with smtplib.SMTP(email_config["smtp_host"], email_config["smtp_port"]) as server:
        server.starttls()
        server.login(email_config["sender"], password)
        server.sendmail(email_config["sender"], email_config["recipient"], msg.as_string())

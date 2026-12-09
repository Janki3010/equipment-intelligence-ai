import smtplib

sender = "Private Person <junu@example.com>"
receiver = "A Test User <sukhi@example.com>"

message = f"""\
Subject: Hi Mailtrap
To: {receiver}
From: {sender}

This is a test e-mail message."""

with smtplib.SMTP("sandbox.smtp.mailtrap.io", 2525) as server:
    server.starttls()
    server.login("36a2c6430c3314", "95ab60ed07dba2")
    server.sendmail(sender, receiver, message)
import boto3 
import datetime 
import sqlite3 
DB = "passwords.db"
SNS_TOPIC_ARN = "arn:aws:sns:us-east-2:YOUR_ACCOUNT_ID:password-reminders" 

def schedule_notification(account, is_sensitive):
  days = 90 if is_sensitive else 180 reminder_data = datetime.datetime.now() + datetime.timedelta(days=days)
  print(f"Notification scheduled for {account} on {reminder_date.date()}") 
  return reminder_date 

def send_notification(account):
  sns = boto3.client("sns", region_name = "us-east-2") 
  message = f"Reminder: Time to change Your password for {account}!"

  try: 
    sns.publish(
      TopicArn=SNS_TOPIC_ARN,
      Message=message,
      Subject="Password Rotation Reminder")
    print(f"Notifications sent for {account}")
  except Exception as e: 
    print(f"Could not send notification: {e}")

def check_reminders():
  conn = sqlite3.connect(DB)
  c = conn.cursor()
  c.execute("SELECT account, next_reminder FROM passwords") 
  rows = c.fecthall()
  con.close()
  
  for account, next_reminder in rows:reminder_date = datetime.datetime.fromisoformat(next_reminder)
    if datetime.datetime.now() >= reminder_date: send_notification(account) 
  

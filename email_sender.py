import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

def send_job_summary(destination_email, jobs_list, smtp_user, smtp_password, smtp_host="smtp.gmail.com", smtp_port=587):
    """
    Formats the top job matches into an HTML email and sends it to the destination email.
    """
    if not destination_email:
        raise ValueError("Destination email cannot be empty.")
    if not jobs_list:
        raise ValueError("Job list cannot be empty.")
        
    msg = MIMEMultipart('alternative')
    msg['Subject'] = "Your Automated Job Search Results"
    msg['From'] = smtp_user
    msg['To'] = destination_email

    # Create HTML body
    html = f"""
    <html>
      <head>
        <style>
          body {{ font-family: Arial, sans-serif; }}
          .job-card {{ border: 1px solid #ddd; padding: 15px; margin-bottom: 15px; border-radius: 5px; }}
          .job-title {{ font-size: 18px; color: #333; margin: 0 0 10px 0; }}
          .company {{ font-weight: bold; color: #555; }}
          .location {{ color: #777; margin-bottom: 10px; }}
          .apply-link {{ display: inline-block; padding: 8px 15px; background-color: #007bff; color: white; text-decoration: none; border-radius: 3px; }}
        </style>
      </head>
      <body>
        <h2>Job Search Results</h2>
        <p>Here are the top matches based on your criteria:</p>
    """
    
    for job in jobs_list:
        html += f"""
        <div class="job-card">
          <h3 class="job-title">{job.get('title', 'Unknown Title')}</h3>
          <p class="company">{job.get('company', 'Unknown Company')}</p>
          <p class="location">{job.get('location', 'Unknown Location')}</p>
          <a class="apply-link" href="{job.get('link', '#')}">View Job</a>
        </div>
        """
        
    html += """
      </body>
    </html>
    """

    part2 = MIMEText(html, 'html')
    msg.attach(part2)

    try:
        server = smtplib.SMTP(smtp_host, smtp_port)
        server.starttls()
        server.login(smtp_user, smtp_password)
        server.sendmail(smtp_user, destination_email, msg.as_string())
        server.quit()
        return True
    except Exception as e:
        print(f"Failed to send email: {e}")
        return False

if __name__ == "__main__":
    pass

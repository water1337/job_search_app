import customtkinter as ctk
from tkinter import filedialog, messagebox
import json
import os
import threading

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class JobSearchApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Automated Job Search App")
        self.geometry("600x700")
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        self.grid_columnconfigure(1, weight=1)
        
        # Location
        ctk.CTkLabel(self, text="Location:").grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        self.loc_entry = ctk.CTkEntry(self, placeholder_text="Hanford, California")
        self.loc_entry.grid(row=0, column=1, padx=20, pady=(20, 10), sticky="ew")
        
        # Radius
        ctk.CTkLabel(self, text="Radius (miles):").grid(row=1, column=0, padx=20, pady=10, sticky="w")
        self.rad_entry = ctk.CTkEntry(self)
        self.rad_entry.insert(0, "25")
        self.rad_entry.grid(row=1, column=1, padx=20, pady=10, sticky="ew")
        
        # Resume Upload
        ctk.CTkLabel(self, text="Resume (.pdf, .docx):").grid(row=2, column=0, padx=20, pady=10, sticky="w")
        self.upload_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.upload_frame.grid(row=2, column=1, padx=20, pady=10, sticky="ew")
        self.upload_frame.grid_columnconfigure(0, weight=1)
        self.file_path_var = ctk.StringVar()
        ctk.CTkLabel(self.upload_frame, textvariable=self.file_path_var, text_color="gray", anchor="w").grid(row=0, column=0, sticky="ew", padx=(0, 10))
        ctk.CTkButton(self.upload_frame, text="Browse", command=self.browse_file, width=80).grid(row=0, column=1, sticky="e")
        
        # Keywords
        ctk.CTkLabel(self, text="Keywords:").grid(row=3, column=0, padx=20, pady=10, sticky="nw")
        self.key_textbox = ctk.CTkTextbox(self, height=100)
        self.key_textbox.grid(row=3, column=1, padx=20, pady=10, sticky="ew")
        self.key_textbox.insert("0.0", "IT Technician, Network Support, CCNA")
        
        # Email & Credentials
        self.email_label = ctk.CTkLabel(self, text="Destination Email:")
        self.email_label.grid(row=4, column=0, padx=20, pady=10, sticky="w")
        self.email_entry = ctk.CTkEntry(self)
        self.email_entry.grid(row=4, column=1, padx=20, pady=10, sticky="ew")
        
        self.settings_frame = ctk.CTkFrame(self)
        self.settings_frame.grid(row=5, column=0, columnspan=2, padx=20, pady=20, sticky="ew")
        self.settings_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(self.settings_frame, text="Gemini API Key:").grid(row=0, column=0, padx=10, pady=(10, 5), sticky="w")
        self.api_entry = ctk.CTkEntry(self.settings_frame, show="*")
        self.api_entry.grid(row=0, column=1, padx=10, pady=(10, 5), sticky="ew")
        
        ctk.CTkLabel(self.settings_frame, text="SMTP Email:").grid(row=1, column=0, padx=10, pady=5, sticky="w")
        self.smtp_user_entry = ctk.CTkEntry(self.settings_frame)
        self.smtp_user_entry.grid(row=1, column=1, padx=10, pady=5, sticky="ew")
        
        ctk.CTkLabel(self.settings_frame, text="SMTP App Password:").grid(row=2, column=0, padx=10, pady=(5, 10), sticky="w")
        self.smtp_pass_entry = ctk.CTkEntry(self.settings_frame, show="*")
        self.smtp_pass_entry.grid(row=2, column=1, padx=10, pady=(5, 10), sticky="ew")
        
        # Start Button
        self.start_btn = ctk.CTkButton(self, text="Start Automated Search", command=self.start_search, height=50, font=("Arial", 16, "bold"))
        self.start_btn.grid(row=6, column=0, columnspan=2, padx=20, pady=20, sticky="ew")
        
        self.status_var = ctk.StringVar(value="Ready")
        ctk.CTkLabel(self, textvariable=self.status_var, text_color="gray").grid(row=7, column=0, columnspan=2, padx=20, pady=(0, 20))

        self.load_settings()

    def browse_file(self):
        filename = filedialog.askopenfilename(title="Select Resume", filetypes=(("PDF Files", "*.pdf"), ("Word Files", "*.docx")))
        if filename:
            self.file_path_var.set(filename)
            api_key = self.api_entry.get().strip()
            if not api_key:
                messagebox.showwarning("API Key Missing", "Please enter your Gemini API Key.")
                return
            threading.Thread(target=self.process_resume, args=(filename, api_key), daemon=True).start()

    def process_resume(self, filename, api_key):
        from resume_parser import parse_resume
        from ai_extractor import extract_keywords_from_resume
        try:
            os.environ["GEMINI_API_KEY"] = api_key
            text = parse_resume(filename)
            keywords = extract_keywords_from_resume(text)
            self.after(0, lambda: self._append_keywords(keywords))
        except Exception as e:
            self.after(0, lambda: messagebox.showerror("Error", f"Failed: {str(e)}"))

    def _append_keywords(self, new_keywords):
        current = self.key_textbox.get("1.0", "end-1c").strip()
        combined = f"{current}, {new_keywords}" if current else new_keywords
        self.key_textbox.delete("1.0", "end")
        self.key_textbox.insert("1.0", combined)

    def start_search(self):
        location = self.loc_entry.get() or "Hanford, California"
        radius = self.rad_entry.get() or "25"
        keywords = self.key_textbox.get("1.0", "end-1c").strip()
        dest_email = self.email_entry.get().strip()
        api_key = self.api_entry.get().strip()
        smtp_user = self.smtp_user_entry.get().strip()
        smtp_pass = self.smtp_pass_entry.get().strip()

        if not keywords:
            messagebox.showwarning("Missing Info", "Please provide keywords.")
            return

        self.status_var.set("Searching for jobs...")
        threading.Thread(target=self.execute_search, args=(location, radius, keywords, dest_email, smtp_user, smtp_pass), daemon=True).start()

    def execute_search(self, location, radius, keywords, dest_email, smtp_user, smtp_pass):
        from scraper import search_jobs
        from email_sender import send_job_summary

        try:
            jobs = search_jobs(location, radius, keywords)
            if not jobs:
                self.after(0, lambda: self.status_var.set("No jobs found."))
                self.after(0, lambda: messagebox.showinfo("Result", "No jobs found matching criteria."))
                return

            self.after(0, lambda: self.status_var.set(f"Found {len(jobs)} jobs. Sending email..."))

            if dest_email and smtp_user and smtp_pass:
                success = send_job_summary(dest_email, jobs, smtp_user, smtp_pass)
                if success:
                    self.after(0, lambda: self.status_var.set("Email sent successfully!"))
                    self.after(0, lambda: messagebox.showinfo("Success", "Email sent successfully!"))
                else:
                    self.after(0, lambda: self.status_var.set("Failed to send email."))
                    self.after(0, lambda: messagebox.showerror("Error", "Failed to send email. Check credentials."))
            else:
                self.after(0, lambda: self.status_var.set(f"Found {len(jobs)} jobs. (No email configured)"))
                # Display jobs found in a messagebox since email wasn't sent
                jobs_str = "\n".join([f"- {j['title']} at {j['company']}" for j in jobs[:5]])
                self.after(0, lambda: messagebox.showinfo("Jobs Found", f"Top matches:\n{jobs_str}\n\nConfigure email to receive full links."))

        except Exception as e:
            self.after(0, lambda: self.status_var.set("Error during search."))
            self.after(0, lambda: messagebox.showerror("Error", str(e)))

    def save_settings(self):
        settings = {
            "email": self.email_entry.get(),
            "api_key": self.api_entry.get(),
            "smtp_user": self.smtp_user_entry.get(),
            "smtp_pass": self.smtp_pass_entry.get()
        }
        with open("settings.json", "w") as f:
            json.dump(settings, f)

    def load_settings(self):
        if os.path.exists("settings.json"):
            try:
                with open("settings.json", "r") as f:
                    settings = json.load(f)
                self.email_entry.insert(0, settings.get("email", ""))
                self.api_entry.insert(0, settings.get("api_key", ""))
                self.smtp_user_entry.insert(0, settings.get("smtp_user", ""))
                self.smtp_pass_entry.insert(0, settings.get("smtp_pass", ""))
            except Exception as e:
                print(f"Error loading settings: {e}")

    def on_closing(self):
        self.save_settings()
        self.destroy()

if __name__ == "__main__":
    app = JobSearchApp()
    app.mainloop()

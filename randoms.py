import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report

# Analysis report to store results
analysis_report = []

def analyze_log():
    file_path = filedialog.askopenfilename(title="Select Log File", filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")])
    if not file_path:
        return

    # Read the log file
    with open(file_path, 'r') as file:
        logs = file.readlines()
    log_display.insert("end", "".join(logs) + "\n")

    # Analyze basic log details
    analysis_report.append(f"File Analyzed: {file_path}\n")
    analysis_report.append(f"Total Requests: {len(logs)}\n")

    # Count errors (404 and 500)
    error_count = sum(1 for line in logs if "404" in line or "500" in line)
    failure_rate = (error_count / len(logs)) * 100 if logs else 0
    analysis_report.append(f"Total Errors: {error_count}\n")
    analysis_report.append(f"Failure Rate: {failure_rate:.2f}%\n")

    # List up to 5 error details
    error_details = [line.strip() for line in logs if "404" in line or "500" in line][:5]
    analysis_report.append("Error Details (First 5):\n" + "\n".join(error_details) + "\n")

    # Use the log data file for training the model
    try:
        # Load dataset and preprocess
        dataset = pd.read_csv(file_path)
        if 'Status' not in dataset.columns:
            raise ValueError("Dataset must contain a 'status' column.")

        # Example preprocessing: filtering numeric columns for simplicity
        features = dataset.drop(columns=['Status'], errors='ignore')
        labels = dataset['Status']

        # Convert categorical data to numeric if necessary
        for column in features.select_dtypes(include=['object']).columns:
            features[column] = features[column].astype('category').cat.codes

        # Split dataset into training and testing sets
        X_train, X_test, y_train, y_test = train_test_split(features, labels, test_size=0.2, random_state=42)

        # Train the Random Forest Classifier
        model = RandomForestClassifier(n_estimators=10, random_state=42)
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)

        # Generate a classification report
        report = classification_report(y_test, y_pred)
        analysis_report.append("--- Log Analysis Report ---\n")
        analysis_report.append(report + "\n")

        # Display the report in the log_display
        log_display.insert("end", f"\n{report}\n")

    except Exception as e:
        messagebox.showerror("Error", f"An error occurred while processing the dataset: {str(e)}")
        return

def export_report():
    if not analysis_report:
        messagebox.showwarning("Warning", "No analysis report to save.")
        return

    # Ask user where to save the report
    save_path = filedialog.asksaveasfilename(
        title="Save Report",
        defaultextension=".txt",
        filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
    )

    if save_path:
        # Write the report to the file
        with open(save_path, 'w') as report_file:
            report_file.write("\n".join(analysis_report))
        messagebox.showinfo("Report Saved", f"Report saved to {save_path}")

# Initialize the GUI
root = tk.Tk()
root.title("Log File Analyzer")
root.geometry("800x600")

# Create main content frame
content_frame = tk.Frame(root)
content_frame.pack(pady=10, padx=10)

# Log display
log_display = scrolledtext.ScrolledText(content_frame, wrap=tk.WORD, width=80, height=20, font=("Comic Sans MS", 12))
log_display.pack(pady=10)

# Buttons for analysis and exporting
tk.Button(content_frame, text="Analyze Log", font=("Comic Sans MS", 12), bg="white", command=analyze_log).pack(pady=10)
tk.Button(content_frame, text="Export Report", font=("Comic Sans MS", 12), bg="white", command=export_report).pack(pady=5)

# Run the application
root.mainloop()

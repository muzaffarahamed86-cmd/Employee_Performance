import csv
import json
import os
import matplotlib.pyplot as plt

# ---------- Function Definitions ----------

def read_employee_data(filename):
    """Read employee performance data from a CSV file."""
    employees = []
    try:
        with open(filename, mode='r') as file:
            reader = csv.DictReader(file)
            for row in reader:
                try:
                    emp = {
                        "EmployeeID": row.get("EmployeeID", "").strip(),
                        "Name": row.get("Name", "").strip(),
                        "Department": row.get("Department", "").strip(),
                        "PerformanceScore": float(row.get("PerformanceScore", 0)),
                        "Attendance": float(row.get("Attendance", 0)),
                        "Teamwork": float(row.get("Teamwork", 0)),
                        "Projects": int(row.get("Projects", 0))
                    }
                    employees.append(emp)
                except ValueError:
                    print(f"⚠️ Skipping invalid data row: {row}")
    except FileNotFoundError:
        print(f"❌ Error: File '{filename}' not found. Please check the path.")
        return []
    except Exception as e:
        print(f"❌ Unexpected error while reading file: {e}")
        return []
    return employees


def calculate_final_score(emp):
    """Weighted average calculation."""
    weights = {
        "PerformanceScore": 0.5,
        "Attendance": 0.2,
        "Teamwork": 0.2,
        "Projects": 0.1
    }
    final = (
        emp["PerformanceScore"] * weights["PerformanceScore"] +
        emp["Attendance"] * weights["Attendance"] +
        emp["Teamwork"] * weights["Teamwork"] +
        emp["Projects"] * 10 * weights["Projects"]
    )
    return round(final, 2)


def assign_grade(score):
    """Assign performance grade."""
    if score >= 90:
        return "A (Outstanding)"
    elif score >= 80:
        return "B (Excellent)"
    elif score >= 70:
        return "C (Good)"
    elif score >= 60:
        return "D (Satisfactory)"
    else:
        return "E (Needs Improvement)"


def find_top_performers(employees):
    """Identify top performer(s) based on score."""
    if not employees:
        return []
    max_score = max(emp["FinalScore"] for emp in employees)
    return [emp for emp in employees if emp["FinalScore"] == max_score]


def save_report(employees, filename="performance_report.txt"):
    """Save results to a text file."""
    try:
        with open(filename, "w") as file:
            header = f"{'ID':<10} | {'Name':<15} | {'Dept':<12} | {'Score':<6} | {'Grade'}\n"
            file.write(header)
            file.write("-" * len(header) + "\n")
            for emp in employees:
                file.write(f"{emp['EmployeeID']:<10} | {emp['Name']:<15} | {emp['Department']:<12} | {emp['FinalScore']:<6} | {emp['Grade']}\n")
        print(f"\n✅ Performance report saved as {filename}")
    except OSError as e:
        print(f"❌ Error: Could not save report file. {e}")


def save_json(employees, filename="performance_data.json"):
    """Save results to JSON for HR dashboard integration."""
    try:
        with open(filename, "w") as file:
            json.dump(employees, file, indent=4)
        print(f"💾 JSON data saved to {filename} (for HR dashboard)")
    except OSError as e:
        print(f"❌ Error: Could not save JSON file. {e}")


# ---------- Chart Generation (Visualization) ----------

def generate_charts(employees, output_dir="reports"):
    """
    Generate charts for visual performance insights and save them as PNG files.
    Parameters
    ----------
    employees : list[dict]
        A list of employee records. Each record must include the keys:
        - "Name" (str): employee name, used as x-axis labels for the bar chart.
        - "FinalScore" (int | float): numeric score used for the bar chart heights.
        - "Grade" (str): grade string where the first whitespace-separated token
          is taken as the grade label (e.g., "A" from "A - Excellent").
    output_dir : str, optional
        Directory path where generated chart images will be saved (default: "reports").
    Behavior / Side effects
    -----------------------
    - Ensures the output directory exists (creates it if missing).
    - Generates two charts using matplotlib:
      1) A bar chart of employee final scores saved as
         "<output_dir>/performance_scores_chart.png".
      2) A pie chart of grade distribution (based on the first token of the
         "Grade" field) saved as "<output_dir>/grade_distribution_chart.png".
    - Prints a success message when charts are written, or an error message if
      generation fails.
    - The order of bars corresponds to the order of entries in the `employees` list.
    Returns
    -------
    None
    Exceptions
    ----------
    - The function catches and prints any exception raised during chart generation
      and does not propagate it. Callers should inspect printed output to detect
      failures.
    Dependencies
    ------------
    - Expects matplotlib.pyplot (as plt) and the os module to be available.
    Notes
    -----
    - The function closes matplotlib figures after saving to free resources.
    - If "Grade" values contain more than one token, only the first token is used
      to compute distribution counts.
    """
    """Generate charts for visual performance insights."""
    try:
        # Create visualization folder if missing
        os.makedirs(output_dir, exist_ok=True)

        # 1️⃣ Bar chart – Overall performance per employee
        names = [emp["Name"] for emp in employees]
        scores = [emp["FinalScore"] for emp in employees]

        plt.figure(figsize=(8, 5))
        plt.bar(names, scores)
        plt.title("Employee Performance Scores")
        plt.xlabel("Employee")
        plt.ylabel("Final Score")
        plt.xticks(rotation=45, ha="right")
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, "performance_scores_chart.png"))
        plt.close()

        # 2️⃣ Pie chart – Distribution of grades
        grades = [emp["Grade"].split()[0] for emp in employees]  # A, B, C...
        unique_grades = sorted(set(grades))
        grade_counts = [grades.count(g) for g in unique_grades]

        plt.figure(figsize=(6, 6))
        plt.pie(grade_counts, labels=unique_grades, autopct='%1.1f%%', startangle=90)
        plt.title("Grade Distribution")
        plt.savefig(os.path.join(output_dir, "grade_distribution_chart.png"))
        plt.close()

        print("📊 Charts generated successfully inside 'reports/' folder.")

    except Exception as e:
        print(f"⚠️ Chart generation failed: {e}")


# ---------- Main Program ----------

def main():
    print("=== Employee Performance Review System (CSV + Charts) ===")
    input_file = input("Enter CSV file name (with path if needed): ").strip()

    employees = read_employee_data(input_file)
    if not employees:
        print("⚠️ No valid employee data found. Exiting program.")
        return

    # Process employee data
    for emp in employees:
        emp["FinalScore"] = calculate_final_score(emp)
        emp["Grade"] = assign_grade(emp["FinalScore"])

    top = find_top_performers(employees)

    # Output folder
    output_dir = "reports"
    os.makedirs(output_dir, exist_ok=True)

    # Save reports and data
    save_report(employees, os.path.join(output_dir, "performance_report.txt"))
    save_json(employees, os.path.join(output_dir, "performance_data.json"))
    generate_charts(employees, output_dir)

    # Display summary
    print("\n=== Performance Summary ===")
    for emp in employees:
        print(f"{emp['Name']} ({emp['Department']}) → Score: {emp['FinalScore']} → Grade: {emp['Grade']}")

    print("\n🏆 Top Performer(s) This Cycle:")
    for t in top:
        print(f"➡ {t['Name']} ({t['Department']}) with Score: {t['FinalScore']}")


# ---------- Run the Program ----------
if __name__ == "__main__":
    main()

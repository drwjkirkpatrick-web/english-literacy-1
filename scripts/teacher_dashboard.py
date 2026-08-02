#!/usr/bin/env python3
"""
Teacher Dashboard HTML Generator
Produces a single printable HTML report from the progress tracker database.

Usage:
    python3 scripts/teacher_dashboard.py --student Wanjiku_Muthoni --output report.html
    python3 scripts/teacher_dashboard.py --class --output class_report.html
"""

import os
import sys
import sqlite3
import json
from datetime import datetime

TRACKER_DIR = os.path.join(os.path.dirname(__file__), "..", "tracker")
sys.path.insert(0, TRACKER_DIR)
from progress_tracker import ProgressTracker, get_rubric_level, RUBRIC


def generate_student_report_html(student_slug: str, output_path: str):
    tracker = ProgressTracker()
    report = tracker.get_student_report(student_slug)
    tracker.close()

    if not report:
        print(f"No data for student: {student_slug}")
        return

    sessions_html = ""
    for s in report.get("sessions", []):
        color = {"BE": "#e74c3c", "AE": "#e67e22", "ME": "#2ecc71", "EE": "#27ae60"}.get(s.get("rubric_level"), "#95a5a6")
        sessions_html += f"""
        <tr>
            <td>Module {s['module_id']}</td>
            <td>{s['rubric_level']}</td>
            <td style="color:{color};font-weight:bold">{s['accuracy']:.0%}</td>
            <td>{s.get('started_at', 'N/A')}</td>
        </tr>
        """

    badges_html = ""
    for b in report.get("badges", []):
        badges_html += f"<span class='badge'>{b['badge_name']}</span>"
    if not badges_html:
        badges_html = "<em>No badges yet</em>"

    errors_html = ""
    for e in report.get("error_patterns", []):
        errors_html += f"<li>{e['error_pattern']}: {e['count']} times</li>"
    if not errors_html:
        errors_html = "<li>No errors recorded</li>"

    overall_pct = report.get("accuracy_overall", 0) * 100
    overall_color = {"BE": "#e74c3c", "AE": "#e67e22", "ME": "#2ecc71", "EE": "#27ae60"}.get(
        get_rubric_level(report.get("accuracy_overall", 0)), "#95a5a6"
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Student Report: {report['name']}</title>
    <style>
        body {{ font-family: 'Segoe UI', Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }}
        h1 {{ color: #2c3e50; border-bottom: 3px solid #3498db; padding-bottom: 10px; }}
        h2 {{ color: #34495e; margin-top: 30px; }}
        .info-box {{ background: #ecf0f1; padding: 15px; border-radius: 5px; margin: 15px 0; }}
        table {{ width: 100%; border-collapse: collapse; margin: 15px 0; }}
        th, td {{ padding: 10px; text-align: left; border-bottom: 1px solid #bdc3c7; }}
        th {{ background: #3498db; color: white; }}
        .badge {{ display: inline-block; background: #f39c12; color: white; padding: 5px 12px;
                  border-radius: 15px; margin: 3px; font-size: 14px; }}
        .overall {{ font-size: 24px; font-weight: bold; color: {overall_color}; }}
        .error-list {{ background: #fdf2e9; padding: 15px; border-radius: 5px; }}
        @media print {{
            body {{ padding: 0; }}
            .no-print {{ display: none; }}
            h1 {{ page-break-before: avoid; }}
        }}
    </style>
</head>
<body>
    <h1>English Literacy Progress Report</h1>
    <div class="info-box">
        <strong>Student:</strong> {report['name']}<br>
        <strong>Age:</strong> {report.get('age', 'N/A')}<br>
        <strong>Current Module:</strong> {report['current_module']}<br>
        <strong>Total Sessions:</strong> {report['total_sessions']}
    </div>

    <h2>Overall Accuracy</h2>
    <p class="overall">{overall_pct:.0f}% ({get_rubric_level(report.get('accuracy_overall', 0))})</p>

    <h2>Module Progress</h2>
    <table>
        <tr><th>Module</th><th>Rubric</th><th>Accuracy</th><th>Date</th></tr>
        {sessions_html}
    </table>

    <h2>Achievement Badges</h2>
    <p>{badges_html}</p>

    <h2>Error Pattern Analysis</h2>
    <div class="error-list">
        <ul>{errors_html}</ul>
    </div>

    <p class="no-print" style="margin-top:40px;color:#7f8c8d;font-size:12px;">
        Report generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}
    </p>
</body>
</html>"""

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Report saved: {output_path}")


def generate_class_report_html(output_path: str):
    tracker = ProgressTracker()
    report = tracker.class_report()
    tracker.close()

    rows_html = ""
    for s in report.get("students", []):
        color = {"BE": "#e74c3c", "AE": "#e67e22", "ME": "#2ecc71", "EE": "#27ae60"}.get(
            get_rubric_level(s.get("avg_accuracy", 0)), "#95a5a6"
        )
        rows_html += f"""
        <tr>
            <td>{s['name']}</td>
            <td>{s.get('age', 'N/A')}</td>
            <td>{s['current_module']}</td>
            <td>{s['modules_completed']}</td>
            <td style="color:{color};font-weight:bold">{s['avg_accuracy']:.0%}</td>
            <td>{s['total_sessions']}</td>
        </tr>
        """

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Class Report</title>
    <style>
        body {{ font-family: 'Segoe UI', Arial, sans-serif; max-width: 900px; margin: 0 auto; padding: 20px; }}
        h1 {{ color: #2c3e50; border-bottom: 3px solid #3498db; }}
        table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
        th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #bdc3c7; }}
        th {{ background: #3498db; color: white; }}
        .summary {{ background: #ecf0f1; padding: 20px; border-radius: 5px; margin: 20px 0; }}
        @media print {{ body {{ padding: 0; }} }}
    </style>
</head>
<body>
    <h1>Class Literacy Progress Report</h1>
    <div class="summary">
        <strong>Total Students:</strong> {report['count']}<br>
        <strong>Report Date:</strong> {datetime.now().strftime('%Y-%m-%d')}
    </div>
    <table>
        <tr><th>Name</th><th>Age</th><th>Current Module</th><th>Completed</th><th>Avg Accuracy</th><th>Sessions</th></tr>
        {rows_html}
    </table>
</body>
</html>"""

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Class report saved: {output_path}")


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Teacher Dashboard HTML Generator")
    parser.add_argument("--student", type=str, help="Generate report for specific student")
    parser.add_argument("--class", dest="class_report", action="store_true", help="Generate class report")
    parser.add_argument("--output", type=str, default="report.html", help="Output HTML file path")
    args = parser.parse_args()

    if args.student:
        generate_student_report_html(args.student, args.output)
    elif args.class_report:
        generate_class_report_html(args.output)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()

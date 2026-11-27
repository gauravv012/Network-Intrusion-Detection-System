from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd
from flask import Flask, render_template, request, send_file, url_for

from config import UPLOAD_DIR
from inference import analyze_dataframe, make_report

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024
UPLOAD_DIR.mkdir(exist_ok=True)

LAST_REPORT = None
LAST_ANALYSIS = None


@app.route('/', methods=['GET', 'POST'])
def home():
    global LAST_REPORT, LAST_ANALYSIS

    if request.method == 'POST':
        file = request.files.get('file')
        if not file or not file.filename:
            return render_template('error.html', message='Please choose a CSV file.'), 400

        try:
            df = pd.read_csv(file, header=None)
            result = analyze_dataframe(df)
            report = make_report(result)
            LAST_REPORT = report
            LAST_ANALYSIS = result
            report_view = report.assign(
                _priority=(report['status'] == 'Intrusion').astype(int)
            ).sort_values(['_priority', 'window'], ascending=[False, True]).drop(columns='_priority')

            stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            report_path = UPLOAD_DIR / f'intrusion_report_{stamp}.csv'
            report.to_csv(report_path, index=False)

            return render_template(
                'dashboard.html',
                result=result,
                filename=file.filename,
                report_name=report_path.name,
                analyzed_at=datetime.now().strftime('%d %b %Y, %I:%M %p'),
                report_rows=report_view.head(25).to_dict('records'),
                score_labels=list(range(1, len(result.scores) + 1)),
                score_values=result.scores,
            )
        except Exception as exc:
            return render_template('error.html', message=str(exc)), 400

    return render_template('index.html')


@app.route('/download-report')
def download_report():
    reports = sorted(UPLOAD_DIR.glob('intrusion_report_*.csv'), key=lambda p: p.stat().st_mtime, reverse=True)
    if not reports:
        return render_template('error.html', message='No report has been generated yet.'), 404
    return send_file(reports[0], as_attachment=True, download_name=reports[0].name)


@app.route('/about')
def about():
    return render_template('about.html')


@app.errorhandler(413)
def file_too_large(_):
    return render_template('error.html', message='File is larger than the 50 MB upload limit.'), 413


if __name__ == '__main__':
    app.run(debug=True)

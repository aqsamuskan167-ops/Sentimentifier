import logging
from datetime import datetime

from flask import (
    Flask,
    Response,
    abort,
    redirect,
    render_template,
    request,
    url_for,
)
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from config import MEDIA_DIR, MODEL_NAME, SECRET_KEY
from db import init_database
from services.history import export_csv, get_by_id, list_records, save_analysis
from services.sentiment import analyze_text, confidence_level

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

app = Flask(__name__, static_folder=str(MEDIA_DIR), static_url_path="/media")
app.secret_key = SECRET_KEY

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME)


@app.before_request
def ensure_database():
    if not getattr(app, "_db_initialized", False):
        init_database()
        app._db_initialized = True


def _run_analysis(text: str, source_type: str = "text") -> int:
    analysis = analyze_text(tokenizer, model, text)
    return save_analysis(text, analysis, source_type=source_type)


@app.route("/")
def welcome():
    return render_template("welcome.html")


@app.route("/index")
def index():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    text = request.form.get("text", "").strip()
    if not text:
        return render_template("index.html", error="Please enter some text to analyze."), 400
    try:
        record_id = _run_analysis(text, source_type="text")
    except ValueError as exc:
        return render_template("index.html", error=str(exc)), 400
    except Exception:
        logger.exception("Analysis failed")
        return render_template("index.html", error="Analysis failed. Please try again."), 500
    return redirect(url_for("result", record_id=record_id))


@app.route("/upload", methods=["GET", "POST"])
def upload():
    if request.method == "POST":
        file = request.files.get("file")
        if not file or not file.filename:
            return render_template("upload.html", error="Please choose a file."), 400
        if not file.filename.lower().endswith(".txt"):
            return render_template("upload.html", error="Please upload a .txt file."), 400
        try:
            content = file.read().decode("utf-8")
        except UnicodeDecodeError:
            return render_template(
                "upload.html",
                error="Could not read file. Please use UTF-8 encoded text.",
            ), 400
        if not content.strip():
            return render_template("upload.html", error="The file is empty."), 400
        try:
            record_id = _run_analysis(content, source_type="file")
        except Exception:
            logger.exception("File analysis failed")
            return render_template("upload.html", error="Analysis failed. Please try again."), 500
        return redirect(url_for("result", record_id=record_id))
    return render_template("upload.html")


@app.route("/result/<int:record_id>")
def result(record_id: int):
    record = get_by_id(record_id)
    if not record:
        abort(404)
    return render_template(
        "result.html",
        record=record,
        sentiment=record["predicted_sentiment"],
        confidence=record["confidence_percentage"],
        confidence_level=confidence_level(record["confidence_percentage"]),
        positive_score=record["positive_score"],
        neutral_score=record["neutral_score"],
        negative_score=record["negative_score"],
    )


@app.route("/history")
def history():
    page = request.args.get("page", 1, type=int)
    search = request.args.get("search", "", type=str)
    sentiment_filter = request.args.get("sentiment", "", type=str)
    sort = request.args.get("sort", "latest", type=str)

    data = list_records(
        page=page,
        search=search,
        sentiment_filter=sentiment_filter,
        sort=sort,
    )
    return render_template(
        "history.html",
        records=data["records"],
        total=data["total"],
        page=data["page"],
        total_pages=data["total_pages"],
        has_prev=data["has_prev"],
        has_next=data["has_next"],
        search=search,
        sentiment_filter=sentiment_filter,
        sort=sort,
    )


@app.route("/history/export")
def history_export():
    search = request.args.get("search", "", type=str)
    sentiment_filter = request.args.get("sentiment", "", type=str)
    sort = request.args.get("sort", "latest", type=str)

    csv_content = export_csv(
        search=search,
        sentiment_filter=sentiment_filter,
        sort=sort,
    )
    filename = f"sentiment_history_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"
    return Response(
        csv_content,
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


if __name__ == "__main__":
    init_database()
    app.run(debug=True)

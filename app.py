from flask import Flask, render_template, request

from syllabifier import syllabify


app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    if request.method == "POST":
        result = syllabify(request.form["word"])
    return render_template("index.html", result=result)


if __name__ == "__main__":
    app.run(debug=True)

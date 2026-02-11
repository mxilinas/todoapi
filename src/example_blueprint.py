from flask import Blueprint, render_template, abort

page = Blueprint("page", __name__, template_folder="templates")

@page.route("/", defaults={"page" :"index"})
@page.route("/<page>")
def show(page):
    try:
        return render_template("f'pages/{page}.html")
    except:
        return "<p>Template not found </p>"

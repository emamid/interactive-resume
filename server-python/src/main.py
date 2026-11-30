# Equivalent to server/src/index.ts.
# Run it from this directory:
#   python -m src.main
# That is the Python stand-in for `node src` via ts-node-dev, or `node dist/index.js` in production.

import os

from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory
from flask.json.provider import DefaultJSONProvider
from werkzeug.exceptions import HTTPException, NotFound

from src.db import initialize
from src.rest import rest


# class starts a class, like a TypeScript class. A function defined inside it is a method.
# Its first parameter is self, which is `this`.
class ExpressJSONProvider(DefaultJSONProvider):
    # response.json uses JSON.stringify. Flask's provider sorts keys and writes
    # "é" as "\\u00e9". These two flags keep insertion order and non-ASCII text.
    ensure_ascii = False
    sort_keys = False

    def response(self, *args, **kwargs):
        # def starts the method. *args is JavaScript ...args. **kwargs is the object of
        # extra named arguments. Callers of res.json pass the body in one of those two ways.
        # res.json(body) calls JSON.stringify with no spacer, so there is no space
        # after "," or ":". Flask's default dumps adds those spaces and a newline.
        obj = self._prepare_response_obj(args, kwargs)
        body = self.dumps(obj, separators=(",", ":"))
        # Express sets charset=utf-8 on JSON responses.
        return self._app.response_class(body, mimetype="application/json; charset=utf-8")


def _request_url() -> str:
    # -> str is the return type, like `: string` in TypeScript. Python does not check it at runtime.
    # A leading _ on the name marks a helper. That is a convention, like a private function.
    # Express request.url. Flask's full_path keeps a trailing "?" when there is no query.
    full_path = request.full_path
    if full_path.endswith("?"):
        return full_path[:-1]
    return full_path


def _mount_static(app: Flask, url_prefix: str, directory: str | None) -> None:
    # app.use(url_prefix, express.static(directory)).
    # express.static serves index.html for the prefix itself, then any file under it.
    # If the file is missing it calls next(), and the 404 handler below answers.
    if not directory:
        # The Node server passes the env value straight through. express.static throws
        # when that value is undefined, so a normal run always has these directories set.
        return

    prefix = url_prefix.rstrip("/")
    endpoint = "static_" + prefix.strip("/").replace("/", "_")

    def send_index():
        return send_from_directory(directory, "index.html")

    def send_file(filename: str):
        return send_from_directory(directory, filename)

    app.add_url_rule(prefix, endpoint + "_index", send_index)
    app.add_url_rule(prefix + "/", endpoint + "_slash", send_index)
    app.add_url_rule(prefix + "/<path:filename>", endpoint + "_file", send_file)


def create_app() -> Flask:
    # dotEnvConfig({ path: '../.env' }). The path is relative to the process working directory.
    # From server/ or from server-python/, ../.env is the repo root .env. load_dotenv does not
    # replace variables that are already set, same as dotenv's default.
    load_dotenv("../.env")

    data_dir = os.environ.get("RESUME_DATA_DIR")
    # const nodePort = process.env.API_PORT || 3000
    port = int(os.environ.get("API_PORT") or 3000)
    initialize(data_dir)

    # const app = express()
    app = Flask(__name__)
    # jsonify goes through this provider so the body matches response.json.
    app.json = ExpressJSONProvider(app)
    # Express treats /projects and /projects/ as the same route. Flask redirects one to the other
    # unless strict_slashes is off. The clients request the path with no trailing slash.
    app.url_map.strict_slashes = False

    _mount_static(app, "/icons", os.path.join(data_dir, "icons") if data_dir else None)
    _mount_static(app, "/images", os.path.join(data_dir, "images") if data_dir else None)
    _mount_static(app, "/thumbnails", os.path.join(data_dir, "thumbnails") if data_dir else None)
    _mount_static(app, "/react_client", os.environ.get("REACT_CLIENT_DIR"))
    _mount_static(app, "/svelte_client", os.environ.get("SVELTE_CLIENT_DIR"))
    _mount_static(app, "/vue3_client", os.environ.get("VUE3_CLIENT_DIR"))
    _mount_static(app, "/angular_client", os.environ.get("ANGULAR_CLIENT_DIR"))

    # app.use('/api/rest', rest)
    app.register_blueprint(rest, url_prefix="/api/rest")

    redirect_dir = os.path.join(data_dir, "redirect") if data_dir else None

    # @app.get("/") is a decorator on the def under it. It registers that function
    # as app.get('/'). The same @ form is how the /api routes are registered.
    @app.get("/")
    def redirect_index():
        # app.use('/', express.static(`${dataDir}/redirect`)) serves index.html at /.
        return send_from_directory(redirect_dir, "index.html")

    @app.get("/<path:filename>")
    def redirect_file(filename: str):
        # Same static middleware for any other file in the redirect directory.
        # express.static calls next() when the file is not there, which reaches the 404 below.
        target = os.path.join(redirect_dir, filename) if redirect_dir else ""
        if redirect_dir and os.path.isfile(target):
            return send_from_directory(redirect_dir, filename)
        print("Invalid URL: ", _request_url())
        return jsonify(url=_request_url(), originalURL=_request_url()), 404

    @app.errorhandler(NotFound)
    def not_found(_error):
        # The final middleware in index.ts. originalURL is Express's request.originalUrl.
        # For a request that never entered a nested router, it is the same string as request.url.
        print("Invalid URL: ", _request_url())
        return jsonify(url=_request_url(), originalURL=_request_url()), 404

    @app.errorhandler(Exception)
    def on_error(error: Exception):
        # The four-argument Express error middleware. It only runs for next(error) or a thrown error.
        # HTTPException includes 404, which is handled above. Re-raising keeps that split.
        if isinstance(error, HTTPException):
            raise error
        print("error = ", error)
        import traceback
        traceback.print_exc()
        # JSON.stringify(an Error) is "{}" because the message and stack are not enumerable.
        return jsonify(error="{}"), 500

    # Stash the port for the listen call. Express reads it in the same file, outside the routes.
    app.config["API_PORT"] = port
    return app


def main() -> None:
    app = create_app()
    port = app.config["API_PORT"]
    # app.listen(nodePort). Express listens on every interface. Flask's app.run listens on
    # 127.0.0.1 unless host is set, so 0.0.0.0 is what makes nginx's proxy to this machine work.
    # f"..." is a template literal. {port} is ${port}.
    print(f"Server listening on port {port}")
    app.run(host="0.0.0.0", port=port)


# __name__ is "__main__" only when this file is the program you started
# (`python -m src.main`). Importing the file from somewhere else skips main().
if __name__ == "__main__":
    main()

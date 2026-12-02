from flask import Flask, request



app = Flask(__name__)



@app.route('/hello')

def hello():

  name = request.args.get('name')

  return f"Hello, {name}!"



if __name__ == '__main__':

  app.run(debug=True)
from flask import Flask, Response, request

app = Flask(__name__)

@app.get("/hello")
def hello():
    name = request.args.get("name", "visitante")
    return Response(f"Hello, {name}!", mimetype="text/plain")

@app.after_request
def cabeceras(respuesta):
    respuesta.headers["X-Content-Type-Options"] = "nosniff"
    respuesta.headers["Content-Security-Policy"] = "default-src 'none'"
    respuesta.headers["X-Frame-Options"] = "DENY"
    return respuesta

if __name__ == "__main__":
    app.run(debug=False)

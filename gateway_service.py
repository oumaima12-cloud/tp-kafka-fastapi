from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse
import httpx

app = FastAPI()

USERS_SERVICE_URL = "http://127.0.0.1:8000"

@app.get("/api/users/{user_id}")
async def get_user_from_users_service(user_id: int):
    try:
        timeout = httpx.Timeout(15.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.get(f"{USERS_SERVICE_URL}/users/{user_id}")
            return response.json()
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": "Erreur gateway vers users_service: " + str(e)}
        )

HTML_PAGE = """<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>TP Kafka + FastAPI</title>
    <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,500;1,400&family=IBM+Plex+Mono:wght@300;400&display=swap" rel="stylesheet">
    <style>
        :root {
            --cream: #f5f0e8;
            --ink: #1a1510;
            --gold: #c9a84c;
            --gold-light: #e8d5a3;
            --sienna: #8b4513;
            --muted: #7a6f62;
            --surface: #fdfaf4;
            --border: rgba(201, 168, 76, 0.25);
            --shadow: rgba(26, 21, 16, 0.12);
        }

        *, *::before, *::after { margin: 0; padding: 0; box-sizing: border-box; }

        body {
            min-height: 100vh;
            background-color: var(--cream);
            background-image:
                radial-gradient(ellipse at 20% 10%, rgba(201,168,76,0.08) 0%, transparent 55%),
                radial-gradient(ellipse at 80% 90%, rgba(139,69,19,0.06) 0%, transparent 50%);
            color: var(--ink);
            font-family: 'IBM Plex Mono', monospace;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            padding: 40px 20px;
        }

        body::before, body::after {
            content: '';
            position: fixed;
            width: 100px; height: 100px;
            border-color: var(--gold);
            border-style: solid;
            opacity: 0.3;
        }
        body::before { top: 20px; left: 20px; border-width: 1px 0 0 1px; }
        body::after  { bottom: 20px; right: 20px; border-width: 0 1px 1px 0; }

        .wrapper { width: 100%; max-width: 640px; animation: fadeUp 0.6s ease both; }

        @keyframes fadeUp {
            from { opacity: 0; transform: translateY(18px); }
            to   { opacity: 1; transform: translateY(0); }
        }

        header { text-align: center; margin-bottom: 44px; }

        .eyebrow {
            font-size: 10px; letter-spacing: 0.32em; text-transform: uppercase;
            color: var(--gold); margin-bottom: 14px;
            display: flex; align-items: center; justify-content: center; gap: 12px;
        }
        .eyebrow::before, .eyebrow::after {
            content: ''; width: 36px; height: 1px; background: var(--gold); opacity: 0.5;
        }

        h1 {
            font-family: 'Playfair Display', serif;
            font-weight: 400; font-size: clamp(36px, 6vw, 54px);
            line-height: 1.1; color: var(--ink);
        }
        h1 em { font-style: italic; color: var(--sienna); }

        .subtitle {
            margin-top: 10px; font-size: 10px;
            letter-spacing: 0.18em; color: var(--muted); text-transform: uppercase;
        }

        .panel {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 6px;
            padding: 32px 36px;
            box-shadow: 0 8px 40px var(--shadow), inset 0 1px 0 rgba(255,255,255,0.8);
            position: relative;
        }
        .panel::before {
            content: ''; position: absolute;
            top: 0; left: 15%; right: 15%; height: 2px;
            background: linear-gradient(90deg, transparent, var(--gold), transparent);
        }

        .panel-label {
            font-size: 9px; letter-spacing: 0.28em;
            text-transform: uppercase; color: var(--muted); margin-bottom: 16px;
        }

        .input-row { display: flex; gap: 10px; align-items: stretch; }

        .input-wrap { flex: 1; position: relative; }

        .hash-prefix {
            position: absolute; left: 13px; top: 50%; transform: translateY(-50%);
            font-family: 'IBM Plex Mono', monospace; font-size: 14px;
            color: var(--gold); pointer-events: none;
        }

        input[type="number"] {
            width: 100%; padding: 13px 13px 13px 32px;
            font-family: 'IBM Plex Mono', monospace; font-size: 15px;
            color: var(--ink); background: var(--cream);
            border: 1px solid var(--border); border-radius: 4px;
            outline: none; transition: border-color 0.2s, box-shadow 0.2s;
            -moz-appearance: textfield;
        }
        input[type="number"]::-webkit-inner-spin-button,
        input[type="number"]::-webkit-outer-spin-button { -webkit-appearance: none; }
        input[type="number"]::placeholder { color: rgba(122,111,98,0.45); }
        input[type="number"]:focus {
            border-color: var(--gold);
            box-shadow: 0 0 0 3px rgba(201,168,76,0.14);
        }

        button {
            padding: 13px 24px; background: var(--ink); color: var(--gold-light);
            font-family: 'IBM Plex Mono', monospace; font-size: 10px;
            letter-spacing: 0.2em; text-transform: uppercase;
            border: none; border-radius: 4px; cursor: pointer;
            white-space: nowrap; transition: background 0.18s, transform 0.1s;
        }
        button:hover { background: #2e241a; }
        button:active { transform: scale(0.97); }

        #result { margin-top: 22px; min-height: 50px; }

        .loading {
            font-size: 11px; letter-spacing: 0.14em; color: var(--muted);
            text-transform: uppercase; display: flex; align-items: center;
            gap: 6px; padding: 10px 0;
        }
        .dot { animation: blink 1.2s infinite; }
        .dot:nth-child(2) { animation-delay: 0.2s; }
        .dot:nth-child(3) { animation-delay: 0.4s; }
        @keyframes blink { 0%,80%,100%{opacity:.2} 40%{opacity:1} }

        .card { border: 1px solid var(--border); border-radius: 5px; overflow: hidden; animation: fadeUp 0.3s ease both; }

        .card-head { background: var(--ink); padding: 14px 20px; display: flex; align-items: center; gap: 12px; }

        .badge {
            font-size: 9px; letter-spacing: 0.2em; text-transform: uppercase;
            color: var(--gold); border: 1px solid rgba(201,168,76,0.45);
            padding: 3px 10px; border-radius: 20px;
        }

        .card-head h2 {
            font-family: 'Playfair Display', serif;
            font-weight: 400; font-size: 21px; color: var(--cream);
        }

        .card-body { background: var(--surface); padding: 20px; }

        .field { display: flex; gap: 8px; align-items: baseline; margin-bottom: 8px; font-size: 13px; }
        .field-key { font-size: 9px; letter-spacing: 0.2em; text-transform: uppercase; color: var(--muted); min-width: 48px; }

        .divider { height: 1px; background: var(--border); margin: 14px 0; }

        .prod-label { font-size: 9px; letter-spacing: 0.22em; text-transform: uppercase; color: var(--gold); margin-bottom: 10px; }

        .prod-list { list-style: none; display: flex; flex-direction: column; gap: 6px; }
        .prod-list li {
            font-size: 13px; padding: 9px 13px; background: var(--cream);
            border-left: 2px solid var(--gold); border-radius: 0 4px 4px 0;
            display: flex; justify-content: space-between; align-items: center;
        }
        .prod-id { font-size: 10px; color: var(--muted); }

        .empty { font-size: 12px; color: var(--muted); font-style: italic; }

        .error-box {
            border: 1px solid rgba(180,60,40,0.3); background: rgba(180,60,40,0.05);
            border-radius: 5px; padding: 16px 20px;
            display: flex; gap: 12px; align-items: flex-start;
            animation: fadeUp 0.3s ease both;
        }
        .error-icon { font-size: 15px; flex-shrink: 0; margin-top: 1px; }
        .error-box p { font-size: 12px; color: #8b2500; line-height: 1.6; }

        footer {
            margin-top: 28px; text-align: center; font-size: 9px;
            letter-spacing: 0.2em; text-transform: uppercase; color: rgba(122,111,98,0.5);
        }
    </style>
</head>
<body>
    <div class="wrapper">
        <header>
            <div class="eyebrow">Microservices</div>
            <h1>Kafka &amp; <em>FastAPI</em></h1>
            <p class="subtitle">Consultation des utilisateurs</p>
        </header>

        <div class="panel">
            <p class="panel-label">Identifiant utilisateur</p>
            <div class="input-row">
                <div class="input-wrap">
                    <span class="hash-prefix">#</span>
                    <input type="number" id="userId" placeholder="1, 2, 3 ..." min="1" />
                </div>
                <button onclick="searchUser()">Rechercher</button>
            </div>
            <div id="result"></div>
        </div>

        <footer>&mdash; Travaux Pratiques &mdash;</footer>
    </div>

    <script>
        async function searchUser() {
            var userId = document.getElementById("userId").value.trim();
            var resultDiv = document.getElementById("result");

            if (!userId) {
                resultDiv.innerHTML = '<div class="error-box" style="margin-top:18px"><span class="error-icon">&#9888;</span><p>Veuillez saisir un identifiant utilisateur.</p></div>';
                return;
            }

            resultDiv.innerHTML = '<div class="loading" style="margin-top:14px"><span>Chargement</span><span class="dot">&bull;</span><span class="dot">&bull;</span><span class="dot">&bull;</span></div>';

            try {
                var response = await fetch("/api/users/" + userId);
                var data = await response.json();

                if (data.error) {
                    resultDiv.innerHTML = '<div class="error-box" style="margin-top:18px"><span class="error-icon">&#10005;</span><p>' + data.error + '</p></div>';
                    return;
                }

                var products = data.products || [];
                var prodHTML = "";

                if (products.length > 0) {
                    prodHTML = '<ul class="prod-list">';
                    for (var i = 0; i < products.length; i++) {
                        prodHTML += '<li><span>' + products[i].name + '</span><span class="prod-id">ID ' + products[i].id + '</span></li>';
                    }
                    prodHTML += '</ul>';
                } else {
                    prodHTML = '<p class="empty">Aucun produit associ&#233; &#224; ce compte.</p>';
                }

                resultDiv.innerHTML = '<div class="card" style="margin-top:18px">'
                    + '<div class="card-head">'
                    + '<span class="badge">Trouv&#233;</span>'
                    + '<h2>' + data.name + '</h2>'
                    + '</div>'
                    + '<div class="card-body">'
                    + '<div class="field"><span class="field-key">ID</span><span>' + data.id + '</span></div>'
                    + '<div class="field"><span class="field-key">Nom</span><span>' + data.name + '</span></div>'
                    + '<div class="divider"></div>'
                    + '<p class="prod-label">Produits</p>'
                    + prodHTML
                    + '</div></div>';

            } catch (err) {
                resultDiv.innerHTML = '<div class="error-box" style="margin-top:18px"><span class="error-icon">&#10005;</span><p>Impossible de joindre le serveur. V&#233;rifiez que le service est d&#233;marr&#233;.</p></div>';
            }
        }

        document.getElementById("userId").addEventListener("keydown", function(e) {
            if (e.key === "Enter") searchUser();
        });
    </script>
</body>
</html>"""


@app.get("/", response_class=HTMLResponse)
async def home():
    return HTML_PAGE
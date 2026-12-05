<?php
session_start();
if (empty($_SESSION["csrf"])) {
    $_SESSION["csrf"] = bin2hex(random_bytes(16));
}

$url = getenv("TRANSLATOR_URL") ?: "http://localhost:8080/api/translate";

function h($s) {
    return htmlspecialchars((string)$s, ENT_QUOTES, "UTF-8");
}

// returns [http_code, decoded_json_or_null, network_error_or_null]
function api_call(string $method, string $url, string $user, string $pass, ?array $payload = null): array {
    $headers = "Authorization: Basic " . base64_encode("$user:$pass") . "\r\n";
    $opts = ["method" => $method, "timeout" => 90, "ignore_errors" => true];
    if ($payload !== null) {
        $headers .= "Content-Type: application/json\r\n";
        $opts["content"] = json_encode($payload, JSON_UNESCAPED_UNICODE);
    }
    $opts["header"] = $headers;

    $body = @file_get_contents($url, false, stream_context_create(["http" => $opts]));
    if ($body === false) {
        return [0, null, "Cannot reach the server. Is Main running?"];
    }
    $hdrs = function_exists("http_get_last_response_headers")
        ? (http_get_last_response_headers() ?? [])
        : ($http_response_header ?? []);
    preg_match('#HTTP/\S+\s+(\d+)#', $hdrs[0] ?? "", $m);
    return [(int)($m[1] ?? 0), json_decode($body, true), null];
}

$error = null;
$result = null;
$text = "";

if ($_SERVER["REQUEST_METHOD"] === "POST") {
    if (!hash_equals($_SESSION["csrf"], $_POST["csrf"] ?? "")) {
        $error = "Invalid form token. Reload the page.";
    } else {
        $action = $_POST["action"] ?? "";

        if ($action === "login") {
            $u = trim($_POST["username"] ?? "");
            $p = $_POST["password"] ?? "";
            if ($u === "" || $p === "") {
                $error = "Enter username and password.";
            } else {
                [$code, , $err] = api_call("GET", $url, $u, $p);
                if ($err) {
                    $error = $err;
                } elseif ($code === 200) {
                    session_regenerate_id(true);
                    $_SESSION["user"] = $u;
                    $_SESSION["pass"] = $p;
                } elseif ($code === 401) {
                    $error = "Wrong username or password.";
                } else {
                    $error = "Server returned HTTP $code.";
                }
            }
        } elseif ($action === "logout") {
            unset($_SESSION["user"], $_SESSION["pass"]);
        } elseif ($action === "translate" && isset($_SESSION["user"])) {
            $text = trim($_POST["text"] ?? "");
            if ($text !== "") {
                [$code, $data, $err] = api_call("POST", $url, $_SESSION["user"], $_SESSION["pass"], ["text" => $text]);
                if ($err) {
                    $error = $err;
                } elseif ($code === 200 && isset($data["translation"])) {
                    $result = $data["translation"];
                } elseif ($code === 401) {
                    unset($_SESSION["user"], $_SESSION["pass"]);
                    $error = "Session rejected (401). Please sign in again.";
                } else {
                    $error = $data["error"] ?? "HTTP $code";
                }
            }
        }
    }
}

$loggedIn = isset($_SESSION["user"]);
?>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Darija Translator</title>
  <style>
    :root {
      --blue: #2a3fb5;
      --teal: #1f7a7a;
      --terracotta: #c4572b;
      --terracotta-dark: #a4441f;
      --gold: #c9a227;
      --cream: #f7efe0;
      --card: #fffaf0;
      --ink: #2b2218;
      --zellige: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='80' height='80' viewBox='0 0 80 80'%3E%3Cg fill='none' stroke='%231f7a7a' stroke-width='1.2' opacity='.3'%3E%3Crect x='20' y='20' width='40' height='40'/%3E%3Crect x='20' y='20' width='40' height='40' transform='rotate(45 40 40)'/%3E%3Ccircle cx='40' cy='40' r='7'/%3E%3C/g%3E%3C/svg%3E");
    }
    @media (prefers-color-scheme: dark) {
      :root { --cream: #0f1838; --card: #18244d; --ink: #f3e9d2; }
    }

    * { box-sizing: border-box; }
    body {
      margin: 0; min-height: 100vh;
      display: flex; justify-content: center; align-items: flex-start;
      padding: 40px 14px 24px;
      background-color: var(--cream);
      background-image: var(--zellige);
      color: var(--ink);
      font-family: "Segoe UI", system-ui, sans-serif;
    }

    .arch {
      width: min(520px, 100%);
      background: var(--card);
      border: 3px solid var(--gold);
      border-radius: 180px 180px 18px 18px / 140px 140px 18px 18px;
      box-shadow: 0 0 0 6px var(--card), 0 0 0 9px var(--blue), 0 14px 34px #0004;
      padding: 56px 28px 24px;
    }

    .brand { text-align: center; }
    .brand h1 {
      margin: 0; font-size: 40px; color: var(--blue);
      font-family: "Amiri", "Noto Naskh Arabic", "Segoe UI", serif;
    }
    @media (prefers-color-scheme: dark) { .brand h1 { color: var(--gold); } }
    .brand p { margin: 2px 0 0; letter-spacing: 3px; text-transform: uppercase; font-size: 12px; color: var(--teal); }
    .divider { text-align: center; color: var(--gold); letter-spacing: 8px; margin: 12px 0 18px; }

    h2 { margin: 0 0 12px; color: var(--blue); font-size: 20px; }
    @media (prefers-color-scheme: dark) { h2 { color: var(--gold); } }
    label { font-size: 13px; font-weight: 600; color: var(--teal); }
    input, textarea {
      width: 100%; padding: 9px 10px; margin: 4px 0 12px;
      border: 2px solid var(--teal); border-radius: 10px;
      background: var(--cream); color: var(--ink); font-size: 15px; font-family: inherit;
    }
    input:focus, textarea:focus { outline: 3px solid var(--gold); outline-offset: 1px; }

    button {
      padding: 9px 22px; border: 0; border-radius: 10px; cursor: pointer;
      background: var(--terracotta); color: #fff; font-size: 15px; font-weight: 600;
      box-shadow: 0 2px 0 var(--terracotta-dark);
    }
    button:hover { background: var(--terracotta-dark); }
    button:disabled { opacity: .6; cursor: wait; }
    button.ghost { background: transparent; color: var(--blue); border: 2px solid var(--blue); box-shadow: none; padding: 5px 12px; font-size: 13px; }
    @media (prefers-color-scheme: dark) { button.ghost { color: var(--gold); border-color: var(--gold); } }

    .top { display: flex; justify-content: space-between; align-items: center; }
    .out {
      direction: rtl; margin: 16px 0 4px; padding: 14px 16px;
      font-family: "Amiri", "Noto Naskh Arabic", "Segoe UI", "Arial", serif;
      font-size: 26px; line-height: 1.7;
      background: var(--cream); border: 4px double var(--gold); border-radius: 12px;
    }
    .err { color: #c0392b; font-weight: 600; }
    footer { text-align: center; margin-top: 14px; font-size: 13px; color: var(--teal); }
  </style>
</head>
<body>
<main class="arch">
  <header class="brand">
    <h1 lang="ar" dir="rtl">مترجم الدارجة</h1>
    <p>Darija Translator</p>
  </header>
  <div class="divider">✦ ❖ ✦</div>

<?php if (!$loggedIn): ?>

  <h2>Sign in</h2>
  <form method="post">
    <input type="hidden" name="csrf" value="<?= h($_SESSION["csrf"]) ?>">
    <input type="hidden" name="action" value="login">
    <label for="u">Username</label>
    <input id="u" name="username" autofocus>
    <label for="p">Password</label>
    <input id="p" name="password" type="password">
    <button type="submit">Login</button>
  </form>

<?php else: ?>

  <div class="top">
    <h2>English → Darija</h2>
    <form method="post">
      <input type="hidden" name="csrf" value="<?= h($_SESSION["csrf"]) ?>">
      <input type="hidden" name="action" value="logout">
      <button type="submit" class="ghost">Logout (<?= h($_SESSION["user"]) ?>)</button>
    </form>
  </div>
  <form method="post" id="tf">
    <input type="hidden" name="csrf" value="<?= h($_SESSION["csrf"]) ?>">
    <input type="hidden" name="action" value="translate">
    <textarea name="text" id="text" rows="5" placeholder="Text to translate…"><?= h($text) ?></textarea>
    <button type="submit" id="go">Translate</button>
  </form>
  <?php if ($result !== null): ?><p class="out" lang="ar" dir="rtl"><?= h($result) ?></p><?php endif; ?>

<?php endif; ?>
  <?php if ($error): ?><p class="err"><?= h($error) ?></p><?php endif; ?>

  <footer>✦ صنع في المغرب ✦</footer>
</main>

<script>
  const tf = document.getElementById("tf");
  if (tf) {
    tf.addEventListener("submit", () => {
      const b = document.getElementById("go");
      b.textContent = "Translating…";
      setTimeout(() => (b.disabled = true), 0);
    });
    document.getElementById("text").addEventListener("keydown", (e) => {
      if (e.key === "Enter" && e.ctrlKey) tf.requestSubmit();
    });
  }
</script>
</body>
</html>
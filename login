<!DOCTYPE html>
<html lang="en">
<head>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <title>Login - Finance Hub</title>
</head>
<body class="bg-light d-flex align-items-center justify-content-center" style="height: 100vh;">
    <div class="card p-4 shadow-sm" style="width: 350px;">
        <h3 class="text-center mb-3">💰 Finance Hub</h3>
        {% with messages = get_flashed_messages(with_categories=true) %}
            {% if messages %} {% for cat, msg in messages %}
                <div class="alert alert-{{ cat }} p-2 small">{{ msg }}</div>
            {% endfor %} {% endif %}
        {% endwith %}
        <form method="POST">
            <div class="mb-3"><label>Email</label><input type="email" name="email" class="form-control" required></div>
            <div class="mb-3"><label>Password</label><input type="password" name="password" class="form-control" required></div>
            <button type="submit" class="btn btn-primary w-100">Sign In</button>
        </form>
        <p class="text-center mt-3 small">New? <a href="/register">Create an account</a></p>
    </div>
</body>
</html>

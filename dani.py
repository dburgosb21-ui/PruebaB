import re

tabla = {}

def lexer(codigo):
    return [t for t in re.findall(r"(func|print|[A-Za-z_]\w*|\d+\.?\d*|[+\-*/^(),;=]|\S)", codigo) if t.strip()]

def registrar_funcion(toks, i):
    nombre = toks[i+1]
    params = []
    i += 3
    while toks[i] != ')':
        if toks[i] != ',': params.append(toks[i])
        i += 1
    i += 2
    ini = i
    while toks[i] != ';': i += 1
    tabla[nombre] = {"params": params, "expr": toks[ini:i]}
    return i + 1

def resolver(expr, ctx=None):
    if ctx is None: ctx = {}
    exp = " ".join(expr).replace("^", "**")
    for p,v in ctx.items():
        exp = re.sub(rf"\b{p}\b", str(v), exp)

    while re.search(r"[A-Za-z_]\w*\s*\(", exp):
        call = re.search(r"([A-Za-z_]\w*)\s*\(([^)]*)\)", exp)
        fn, argstr = call.groups()
        if fn not in tabla:
            raise NameError(f"función no definida '{fn}'")
        args = [eval(a.strip()) for a in argstr.split(",") if a.strip()]
        if len(args) != len(tabla[fn]["params"]):
            raise ValueError(f"número incorrecto de parámetros en {fn} (esperado {len(tabla[fn]['params'])}, recibido {len(args)})")
        val = resolver(tabla[fn]["expr"], dict(zip(tabla[fn]["params"], args)))
        exp = exp.replace(call.group(0), str(val), 1)

    try:
        r = eval(exp)
        return int(r) if r == int(r) else r
    except ZeroDivisionError:
        raise ZeroDivisionError("división por cero")

def ejecutar(archivo):
    with open(archivo) as f: code = f.read()
    toks = lexer(code)
    i = 0
    while i < len(toks):
        if toks[i] == "func":
            i = registrar_funcion(toks, i)
        elif toks[i] == "print":
            try:
                j, nivel = i+1, 0
                while j < len(toks):
                    if toks[j] == "(": nivel += 1
                    elif toks[j] == ")": nivel -= 1
                    elif toks[j] == ";" and nivel == 0: break
                    j += 1
                print(resolver(toks[i+1:j]))
                i = j+1
            except Exception as e:
                print("Error:", e)
                i += 1
        else:
            i += 1

if __name__ == "__main__":
    ejecutar("codigo.txt")
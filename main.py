import re
import tkinter as tk
from tkinter import filedialog, messagebox

# =====================================================
# TOKENS DEL LENGUAJE
# =====================================================

tokens = [
    ("RESERVADA", r"\b(programa|si|entonces|fin|mientras|hacer|alerta|reporte)\b"),
    ("TIPO", r"\b(entero|decimal|cadena|booleano)\b"),
    ("BOOLEANO", r"\b(verdadero|falso)\b"),
    ("IDENTIFICADOR", r"[a-zA-Z_][a-zA-Z0-9_]*"),
    ("NUMERO_DECIMAL", r"\d+\.\d+"),
    ("NUMERO_ENTERO", r"\d+"),
    ("CADENA", r"\".*?\""),
    ("RELACIONAL", r"(==|!=|>=|<=|>|<)"),
    ("OPERADOR", r"[+\-*/]"),
    ("PUNTOYCOMA", r";"),
    ("ASIGNACION", r"="),
    ("PARENTESIS_ABRE", r"\("),
    ("PARENTESIS_CIERRA", r"\)"),
    ("ESPACIO", r"[ \t\n]+"),
]

# =====================================================
# VARIABLES GLOBALES
# =====================================================

tabla_simbolos = {}
codigo_intermedio_global = []
codigo_objeto_global = []

# =====================================================
# ANALIZADOR LÉXICO
# =====================================================

def lexer(code):

    pos = 0
    resultado = []
    linea = 1
    columna = 1

    while pos < len(code):

        match = None

        for tipo, patron in tokens:

            regex = re.compile(patron)
            match = regex.match(code, pos)

            if match:

                lexema = match.group(0)

                if tipo != "ESPACIO":

                    resultado.append(
                        (tipo, lexema, linea, columna)
                    )

                for c in lexema:

                    if c == "\n":

                        linea += 1
                        columna = 1

                    else:

                        columna += 1

                pos = match.end(0)

                break

        if not match:

            raise Exception(
                f"Error léxico en línea {linea}, columna {columna}: {code[pos]}"
            )

    return resultado

# =====================================================
# ANALIZADOR SINTÁCTICO
# =====================================================

def parse(tokens_generados):

    errores = []

    palabras = [
        t[1]
        for t in tokens_generados
        if t[0] == "RESERVADA"
    ]

    if "programa" not in palabras:

        errores.append(
            "Error sintáctico: falta 'programa'"
        )

    if "si" in palabras:

        if "entonces" not in palabras or "fin" not in palabras:

            errores.append(
                "Error sintáctico: estructura si incompleta"
            )

    if "mientras" in palabras:

        if "hacer" not in palabras or "fin" not in palabras:

            errores.append(
                "Error sintáctico: estructura mientras incompleta"
            )

    if errores:

        return False, errores

    return True, ["Análisis sintáctico correcto"]

# =====================================================
# ANALIZADOR SEMÁNTICO
# =====================================================

def semantico(tokens_generados):

    global tabla_simbolos

    errores = []

    tabla_simbolos = {}

    i = 0

    while i < len(tokens_generados):

        token = tokens_generados[i]

        # =================================================
        # DECLARACIONES
        # =================================================

        if token[0] == "TIPO":

            tipo = token[1]

            if i + 1 < len(tokens_generados):

                siguiente = tokens_generados[i + 1]

                if siguiente[0] == "IDENTIFICADOR":

                    nombre = siguiente[1]

                    if nombre in tabla_simbolos:

                        errores.append(
                            f"Variable duplicada: {nombre}"
                        )

                    else:

                        tabla_simbolos[nombre] = tipo

        # =================================================
        # ASIGNACIONES
        # =================================================

        if token[0] == "IDENTIFICADOR":

            if i > 0 and tokens_generados[i - 1][1] == "programa":

                i += 1
                continue

            if i + 1 < len(tokens_generados):

                siguiente = tokens_generados[i + 1]

                if siguiente[0] == "ASIGNACION":

                    nombre = token[1]

                    if nombre not in tabla_simbolos:

                        errores.append(
                            f"Variable no declarada: {nombre}"
                        )

                    else:

                        valor = tokens_generados[i + 2]

                        tipo_esperado = tabla_simbolos[nombre]

                        # =========================================
                        # ENTERO
                        # =========================================

                        if tipo_esperado == "entero":

                            if valor[0] not in [
                                "NUMERO_ENTERO",
                                "IDENTIFICADOR"
                            ]:

                                errores.append(
                                    f"{nombre} debe ser entero"
                                )

                        # =========================================
                        # DECIMAL
                        # =========================================

                        elif tipo_esperado == "decimal":

                            if valor[0] not in [
                                "NUMERO_DECIMAL",
                                "NUMERO_ENTERO",
                                "IDENTIFICADOR"
                            ]:

                                errores.append(
                                    f"{nombre} debe ser decimal"
                                )

                        # =========================================
                        # CADENA
                        # =========================================

                        elif tipo_esperado == "cadena":

                            if valor[0] not in [
                                "CADENA",
                                "IDENTIFICADOR"
                            ]:

                                errores.append(
                                    f"{nombre} debe ser cadena"
                                )

                        # =========================================
                        # BOOLEANO
                        # =========================================

                        elif tipo_esperado == "booleano":

                            if valor[0] not in [
                                "BOOLEANO",
                                "IDENTIFICADOR"
                            ]:

                                errores.append(
                                    f"{nombre} debe ser booleano"
                                )

        i += 1

    if errores:

        return False, errores

    return True, ["Análisis semántico correcto"]

# =====================================================
# GENERAR CÓDIGO INTERMEDIO
# =====================================================

def generar_codigo_intermedio(tokens_generados):

    global codigo_intermedio_global

    codigo = []

    temporales = 1

    i = 0

    while i < len(tokens_generados):

        token = tokens_generados[i]

        # =================================================
        # ASIGNACIONES
        # =================================================

        if token[0] == "IDENTIFICADOR":

            if i + 2 < len(tokens_generados):

                if tokens_generados[i + 1][0] == "ASIGNACION":

                    variable = token[1]

                    # =============================================
                    # OPERACIONES
                    # =============================================

                    if i + 4 < len(tokens_generados):

                        valor1 = tokens_generados[i + 2][1]
                        operador = tokens_generados[i + 3][1]
                        valor2 = tokens_generados[i + 4][1]

                        if operador in ["+", "-", "*", "/"]:

                            temporal = f"t{temporales}"
                            temporales += 1

                            if operador == "+":

                                op = "ADD"

                            elif operador == "-":

                                op = "SUB"

                            elif operador == "*":

                                op = "MUL"

                            else:

                                op = "DIV"

                            codigo.append(
                                f"({op}, {valor1}, {valor2}, {temporal})"
                            )

                            codigo.append(
                                f"(ASSIGN, {temporal}, -, {variable})"
                            )

                        else:

                            valor = tokens_generados[i + 2][1]

                            codigo.append(
                                f"(ASSIGN, {valor}, -, {variable})"
                            )

                    else:

                        valor = tokens_generados[i + 2][1]

                        codigo.append(
                            f"(ASSIGN, {valor}, -, {variable})"
                        )

        # =================================================
        # ALERTA
        # =================================================

        if token[1] == "alerta":

            if i + 5 < len(tokens_generados):

                if tokens_generados[i + 3][1] == "+":

                    valor1 = tokens_generados[i + 2][1]
                    valor2 = tokens_generados[i + 4][1]

                    temporal = f"t{temporales}"
                    temporales += 1

                    codigo.append(
                        f"(CONCAT, {valor1}, {valor2}, {temporal})"
                    )

                    codigo.append(
                        f"(ALERTA, {temporal})"
                    )

                else:

                    mensaje = tokens_generados[i + 2][1]

                    codigo.append(
                        f"(ALERTA, {mensaje})"
                    )

        # =================================================
        # REPORTE
        # =================================================

        if token[1] == "reporte":

            mensaje = tokens_generados[i + 2][1]

            codigo.append(
                f"(REPORTE, {mensaje})"
            )

        i += 1

    codigo_intermedio_global = codigo

    return codigo

# =====================================================
# GENERAR CÓDIGO OBJETO
# =====================================================

def generar_codigo_objeto(codigo_intermedio):

    global codigo_objeto_global

    codigo_obj = []

    for linea in codigo_intermedio:

        partes = linea.replace("(", "").replace(")", "").split(",")

        instruccion = partes[0].strip()

        # =================================================
        # ASSIGN
        # =================================================

        if instruccion == "ASSIGN":

            valor = partes[1].strip()
            variable = partes[3].strip()

            codigo_obj.append(
                f"MOV {variable}, {valor}"
            )

        # =================================================
        # ADD
        # =================================================

        elif instruccion == "ADD":

            v1 = partes[1].strip()
            v2 = partes[2].strip()
            temp = partes[3].strip()

            codigo_obj.append(f"LOAD {v1}")
            codigo_obj.append(f"PUSH {v2}")
            codigo_obj.append("ADD")
            codigo_obj.append(f"STORE {temp}")

        # =================================================
        # SUB
        # =================================================

        elif instruccion == "SUB":

            v1 = partes[1].strip()
            v2 = partes[2].strip()
            temp = partes[3].strip()

            codigo_obj.append(f"LOAD {v1}")
            codigo_obj.append(f"PUSH {v2}")
            codigo_obj.append("SUB")
            codigo_obj.append(f"STORE {temp}")

        # =================================================
        # MUL
        # =================================================

        elif instruccion == "MUL":

            v1 = partes[1].strip()
            v2 = partes[2].strip()
            temp = partes[3].strip()

            codigo_obj.append(f"LOAD {v1}")
            codigo_obj.append(f"PUSH {v2}")
            codigo_obj.append("MUL")
            codigo_obj.append(f"STORE {temp}")

        # =================================================
        # DIV
        # =================================================

        elif instruccion == "DIV":

            v1 = partes[1].strip()
            v2 = partes[2].strip()
            temp = partes[3].strip()

            codigo_obj.append(f"LOAD {v1}")
            codigo_obj.append(f"PUSH {v2}")
            codigo_obj.append("DIV")
            codigo_obj.append(f"STORE {temp}")

        # =================================================
        # CONCAT
        # =================================================

        elif instruccion == "CONCAT":

            v1 = partes[1].strip()
            v2 = partes[2].strip()
            temp = partes[3].strip()

            codigo_obj.append(f"LOAD {v1}")
            codigo_obj.append(f"LOAD {v2}")
            codigo_obj.append("CONCAT")
            codigo_obj.append(f"STORE {temp}")

        # =================================================
        # ALERTA
        # =================================================

        elif instruccion == "ALERTA":

            mensaje = partes[1].strip()

            codigo_obj.append(
                f"LOAD {mensaje}"
            )

            codigo_obj.append(
                "ALERTA"
            )

        # =================================================
        # REPORTE
        # =================================================

        elif instruccion == "REPORTE":

            mensaje = partes[1].strip()

            codigo_obj.append(
                f"LOAD {mensaje}"
            )

            codigo_obj.append(
                "REPORTE"
            )

    codigo_obj.append("HALT")

    codigo_objeto_global = codigo_obj

    return codigo_obj

# =====================================================
# MÁQUINA VIRTUAL
# =====================================================

def ejecutar(codigo_obj):

    salida = ""

    pila = []

    memoria = {}

    for instruccion in codigo_obj:

        partes = instruccion.split()

        # =================================================
        # MOV
        # =================================================

        if partes[0] == "MOV":

            variable = partes[1].replace(",", "")
            valor = partes[2]

            memoria[variable] = valor

        # =================================================
        # LOAD
        # =================================================

        elif partes[0] == "LOAD":

            valor = " ".join(partes[1:])

            if valor in memoria:

                pila.append(memoria[valor])

            else:

                pila.append(valor)

        # =================================================
        # PUSH
        # =================================================

        elif partes[0] == "PUSH":

            pila.append(partes[1])

        # =================================================
        # ADD
        # =================================================

        elif partes[0] == "ADD":

            b = pila.pop()
            a = pila.pop()

            resultado = float(a) + float(b)

            pila.append(str(resultado))

        # =================================================
        # SUB
        # =================================================

        elif partes[0] == "SUB":

            b = pila.pop()
            a = pila.pop()

            resultado = float(a) - float(b)

            pila.append(str(resultado))

        # =================================================
        # MUL
        # =================================================

        elif partes[0] == "MUL":

            b = pila.pop()
            a = pila.pop()

            resultado = float(a) * float(b)

            pila.append(str(resultado))

        # =================================================
        # DIV
        # =================================================

        elif partes[0] == "DIV":

            b = pila.pop()
            a = pila.pop()

            resultado = float(a) / float(b)

            pila.append(str(resultado))

        # =================================================
        # STORE
        # =================================================

        elif partes[0] == "STORE":

            variable = partes[1]

            memoria[variable] = pila.pop()

        # =================================================
        # CONCAT
        # =================================================

        elif partes[0] == "CONCAT":

            b = pila.pop()
            a = pila.pop()

            resultado = str(a).replace('"', '') + str(b).replace('"', '')

            pila.append(resultado)

        # =================================================
        # ALERTA
        # =================================================

        elif partes[0] == "ALERTA":

            mensaje = pila.pop()

            salida += f"ALERTA: {mensaje}\n"

        # =================================================
        # REPORTE
        # =================================================

        elif partes[0] == "REPORTE":

            mensaje = pila.pop()

            salida += f"REPORTE: {mensaje}\n"

        # =================================================
        # HALT
        # =================================================

        elif partes[0] == "HALT":

            salida += "Programa finalizado\n"

    return salida

# =====================================================
# GUARDAR ARCHIVOS
# =====================================================

def guardar_archivo(nombre, contenido):

    with open(nombre, "w", encoding="utf-8") as archivo:

        archivo.write(contenido)

# =====================================================
# CARGAR ARCHIVO
# =====================================================

def cargar_archivo():

    ruta = filedialog.askopenfilename(
        filetypes=[("RadarScript files", "*.rdr")]
    )

    if ruta:

        with open(ruta, "r", encoding="utf-8") as archivo:

            codigo = archivo.read()

        entrada_text.delete("1.0", tk.END)

        entrada_text.insert(tk.END, codigo)

# =====================================================
# COMPILAR
# =====================================================

def compilar():

    codigo = entrada_text.get("1.0", tk.END)

    try:

        # =================================================
        # LÉXICO
        # =================================================

        tokens_generados = lexer(codigo)

        # =================================================
        # PARSER
        # =================================================

        sintaxis_ok, mensajes_sintaxis = parse(tokens_generados)

        # =================================================
        # SEMÁNTICO
        # =================================================

        semantica_ok, mensajes_semantica = semantico(tokens_generados)

        # =================================================
        # INTERMEDIO
        # =================================================

        codigo_intermedio = generar_codigo_intermedio(tokens_generados)

        # =================================================
        # OBJETO
        # =================================================

        codigo_objeto = generar_codigo_objeto(codigo_intermedio)

        # =================================================
        # GUARDAR ARCHIVOS
        # =================================================

        guardar_archivo(
            "salida.lex",
            "\n".join([str(t) for t in tokens_generados])
        )

        guardar_archivo(
            "salida.sym",
            "\n".join(
                [f"{k} : {v}" for k, v in tabla_simbolos.items()]
            )
        )

        guardar_archivo(
            "salida.int",
            "\n".join(codigo_intermedio)
        )

        guardar_archivo(
            "salida.obj",
            "\n".join(codigo_objeto)
        )

        # =================================================
        # LIMPIAR SALIDA
        # =================================================

        salida_text.delete("1.0", tk.END)

        # =================================================
        # TOKENS
        # =================================================

        salida_text.insert(
            tk.END,
            "========== TOKENS ==========\n\n"
        )

        for t in tokens_generados:

            salida_text.insert(
                tk.END,
                str(t) + "\n"
            )

        # =================================================
        # TABLA DE SÍMBOLOS
        # =================================================

        salida_text.insert(
            tk.END,
            "\n========== TABLA DE SÍMBOLOS ==========\n"
        )

        for k, v in tabla_simbolos.items():

            salida_text.insert(
                tk.END,
                f"{k} : {v}\n"
            )

        # =================================================
        # PARSER
        # =================================================

        salida_text.insert(
            tk.END,
            "\n========== PARSER ==========\n"
        )

        for mensaje in mensajes_sintaxis:

            salida_text.insert(
                tk.END,
                mensaje + "\n"
            )

        # =================================================
        # SEMÁNTICO
        # =================================================

        salida_text.insert(
            tk.END,
            "\n========== SEMÁNTICO ==========\n"
        )

        for mensaje in mensajes_semantica:

            salida_text.insert(
                tk.END,
                mensaje + "\n"
            )

        # =================================================
        # CÓDIGO INTERMEDIO
        # =================================================

        salida_text.insert(
            tk.END,
            "\n========== CÓDIGO INTERMEDIO ==========\n"
        )

        for linea in codigo_intermedio:

            salida_text.insert(
                tk.END,
                linea + "\n"
            )

        # =================================================
        # CÓDIGO OBJETO
        # =================================================

        salida_text.insert(
            tk.END,
            "\n========== CÓDIGO OBJETO ==========\n"
        )

        for linea in codigo_objeto:

            salida_text.insert(
                tk.END,
                linea + "\n"
            )

        if sintaxis_ok and semantica_ok:

            messagebox.showinfo(
                "Compilación",
                "Compilación exitosa"
            )

        else:

            messagebox.showerror(
                "Errores",
                "Se encontraron errores"
            )

    except Exception as e:

        messagebox.showerror(
            "Error",
            str(e)
        )

# =====================================================
# EJECUTAR VM
# =====================================================

def ejecutar_vm():

    salida_text.insert(
        tk.END,
        "\n========== EJECUCIÓN VM ==========\n"
    )

    resultado = ejecutar(codigo_objeto_global)

    salida_text.insert(
        tk.END,
        resultado + "\n"
    )

# =====================================================
# INTERFAZ GRÁFICA
# =====================================================

ventana = tk.Tk()

ventana.title("RadarScript Compiler")

ventana.geometry("950x750")

# =====================================================
# BOTÓN CARGAR
# =====================================================

btn_cargar = tk.Button(
    ventana,
    text="Cargar archivo",
    command=cargar_archivo,
    width=20,
    bg="lightblue"
)

btn_cargar.pack(pady=5)

# =====================================================
# BOTÓN COMPILAR
# =====================================================

btn_compilar = tk.Button(
    ventana,
    text="Compilar",
    command=compilar,
    width=20,
    bg="lightgreen"
)

btn_compilar.pack(pady=5)

# =====================================================
# BOTÓN VM
# =====================================================

btn_ejecutar = tk.Button(
    ventana,
    text="Ejecutar VM",
    command=ejecutar_vm,
    width=20,
    bg="orange"
)

btn_ejecutar.pack(pady=5)

# =====================================================
# ENTRADA
# =====================================================

label_entrada = tk.Label(
    ventana,
    text="Código Fuente RadarScript"
)

label_entrada.pack()

entrada_text = tk.Text(
    ventana,
    height=15,
    width=110
)

entrada_text.pack(pady=10)

# =====================================================
# SALIDA
# =====================================================

label_salida = tk.Label(
    ventana,
    text="Resultado de Compilación"
)

label_salida.pack()

salida_text = tk.Text(
    ventana,
    height=25,
    width=110
)

salida_text.pack(pady=10)

# =====================================================
# EJECUTAR
# =====================================================

ventana.mainloop()

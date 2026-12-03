# ======================================================================
#  PROYECTO: RESISTENCIA ELÉCTRICA (ARREGLOS)
#  Materia: Estructuras de Datos y Algoritmos
#  Equipo: Dylan Yeshua Herrera Verde, Antonio Julian Perdomo Peralta,
#          Andrés Elías May Sánchez, Jonatan Fernando Mendoza Carrasco
#  Estructura de datos: arreglos de tamaño fijo ([0] * n)
#
#  Contenido del archivo:
#    1. Librerías
#    2. Clase Resistencia: validación y bandas de color (R1)
#    3. Clase GeneradorResistencias: arreglo de n resistencias, serie y paralelo (R2, R3)
#    4. Clase AplicacionResistencia: ventana con dos pestañas
#    5. Programa principal (main)
# ======================================================================

# ---- 1. LIBRERÍAS ----
# random: valores aleatorios | tkinter/ttk/messagebox: ventana, pestañas y avisos
import random
import tkinter as tk
from tkinter import ttk, messagebox


# ----------------------------------------------------------------------
# LÓGICA (sin interfaz)
# ----------------------------------------------------------------------
# 2. Clase Resistencia
class Resistencia:
    """Representa una resistencia eléctrica y calcula sus bandas de
    color a partir de su valor en ohmios."""

    # Arreglo de colores: el ÍNDICE de cada posición es el dígito que
    # representa (COLORES[4] -> Amarillo, porque Amarillo vale 4).
    COLORES = [
        ("Negro",    "#000000"),   # 0
        ("Marrón",   "#8B4513"),   # 1
        ("Rojo",     "#FF0000"),   # 2
        ("Naranja",  "#FFA500"),   # 3
        ("Amarillo", "#FFD700"),   # 4
        ("Verde",    "#008000"),   # 5
        ("Azul",     "#0000FF"),   # 6
        ("Violeta",  "#8A2BE2"),   # 7
        ("Gris",     "#808080"),   # 8
        ("Blanco",   "#FFFFFF"),   # 9
    ]

    # Límites de una resistencia real que se pueda marcar con 3 bandas
    # (dos cifras + multiplicador), dentro del rango del proyecto.
    VALOR_MINIMO = 10                  # 10 Ω  -> Marrón, Negro, Negro
    VALOR_MAXIMO = 1_000_000_000       # 1 GΩ  -> Marrón, Negro, Gris

    # Constructor: valida el rango y que sea una resistencia real
    def __init__(self, valorOhmios):
        valorOhmios = int(valorOhmios)
        if valorOhmios < self.VALOR_MINIMO or valorOhmios > self.VALOR_MAXIMO:
            raise ValueError("El valor debe estar entre 10 Ω y 1,000,000,000 Ω.")
        self.valorOhmios = valorOhmios
        if not self.esValorReal():
            raise ValueError(
                "Ese valor no existe como resistencia de 3 bandas.\n"
                "Solo puede tener dos cifras significativas seguidas de ceros "
                "(por ejemplo 160, 4700 o 5800).")

    # Arreglo con los dígitos del valor
    def obtenerDigitos(self):
        """Guarda cada dígito del valor en un arreglo de tamaño fijo.
        Ejemplo: 4700 -> [4, 7, 0, 0]"""
        texto = str(self.valorOhmios)
        digitos = [0] * len(texto)         # arreglo con un lugar por dígito
        for i in range(len(texto)):
            digitos[i] = int(texto[i])
        return digitos

    # Validación: solo dos cifras significativas seguidas de ceros
    def esValorReal(self):
        """Una resistencia de 3 bandas solo marca 2 cifras: después de la
        segunda posición del arreglo todos los dígitos deben ser 0."""
        digitos = self.obtenerDigitos()
        for i in range(2, len(digitos)):
            if digitos[i] != 0:
                return False
        return True

    # R1: arreglo de 3 bandas (primera, segunda y multiplicador)
    def obtenerBandasDeColor(self):
        """Devuelve un arreglo de 3 bandas: [primera, segunda, multiplicador].
        Cada banda es una tupla (nombre del color, color hexadecimal)."""
        digitos = self.obtenerDigitos()
        exponente = len(digitos) - 2       # ceros que siguen a las dos cifras

        bandas = [None] * 3                # arreglo de 3 posiciones
        bandas[0] = self.COLORES[digitos[0]]
        bandas[1] = self.COLORES[digitos[1]]
        bandas[2] = self.COLORES[exponente]
        return bandas

    def obtenerNombresDeColores(self):
        """Texto corto con los tres colores, por ejemplo 'Amarillo, Violeta, Rojo'."""
        bandas = self.obtenerBandasDeColor()
        return f"{bandas[0][0]}, {bandas[1][0]}, {bandas[2][0]}"

    def __str__(self):
        return f"Resistencia({self.valorOhmios} Ω)"


# 3. Clase GeneradorResistencias
class GeneradorResistencias:
    """Genera n resistencias aleatorias realistas en un arreglo de tamaño n y
    calcula sus totales en serie y en paralelo."""

    VALOR_MINIMO = 10                      # 10 Ω
    VALOR_MAXIMO = 1000                    # 1 kΩ: valores realistas de laboratorio

    # Arreglo con la serie comercial E24 (tolerancia 5 %): son las dos
    # cifras con las que se fabrican las resistencias que se venden.
    SERIE_E24 = [10, 11, 12, 13, 15, 16, 18, 20, 22, 24, 27, 30,
                 33, 36, 39, 43, 47, 51, 56, 62, 68, 75, 82, 91]
    EXPONENTE_MAXIMO = 2                   # multiplicador x1, x10 o x100

    # Constructor: crea el arreglo de tamaño n y lo llena
    def __init__(self, cantidad):
        if cantidad <= 0:
            raise ValueError("La cantidad de resistencias (n) debe ser mayor a 0.")
        self.cantidad = cantidad
        self.resistencias = [0] * cantidad     # arreglo de tamaño fijo n
        self._generarValores()

    # R2: llenar cada posición con una resistencia real (serie E24, 10 a 1000 Ω)
    def _generarValores(self):
        """Llena cada posición del arreglo con una resistencia real:
        dos cifras de la serie E24 por un multiplicador x1, x10 o x100.
        Si el valor pasa de VALOR_MAXIMO se elige otro, así todos quedan
        entre 10 Ω y 1000 Ω (10, 11, ..., 91, 100, 110, ..., 910, 1000)."""
        for i in range(self.cantidad):
            valor = self.VALOR_MAXIMO + 1
            while valor > self.VALOR_MAXIMO:
                cifras = self.SERIE_E24[random.randint(0, len(self.SERIE_E24) - 1)]
                exponente = random.randint(0, self.EXPONENTE_MAXIMO)
                valor = cifras * 10 ** exponente
            self.resistencias[i] = valor

    def obtenerResistencia(self, indice):
        """Acceso directo por índice: O(1)."""
        return self.resistencias[indice]

    # R2: total en serie recorriendo el arreglo
    def calcularTotalSerie(self):
        """Rts = R1 + R2 + ... + RN"""
        suma = 0
        for i in range(self.cantidad):
            suma += self.resistencias[i]
        return suma

    # R3: suma de inversos (fórmula del enunciado)
    def calcularSumaInversos(self):
        """1/R1 + 1/R2 + ... + 1/RN (los valores son >= 10, nunca 0)."""
        suma = 0.0
        for i in range(self.cantidad):
            suma += 1 / self.resistencias[i]
        return suma

    # R3: total en paralelo = inverso de la suma de inversos
    def calcularTotalParalelo(self):
        """Rtp = 1 / (1/R1 + 1/R2 + ... + 1/RN)"""
        return 1 / self.calcularSumaInversos()


# ----------------------------------------------------------------------
# INTERFAZ GRÁFICA
# ----------------------------------------------------------------------
# 4. Clase AplicacionResistencia
class AplicacionResistencia:

    def __init__(self, raiz):
        self.raiz = raiz
        self.raiz.title("Proyecto de Arreglos - Resistencia Eléctrica")
        self.raiz.geometry("640x580")
        self.raiz.resizable(False, False)

        self._crearNotebook()

    # Crea las dos pestañas: colores y serie/paralelo
    def _crearNotebook(self):
        notebook = ttk.Notebook(self.raiz)
        notebook.pack(expand=True, fill="both", padx=10, pady=10)

        pestañaColores = ttk.Frame(notebook)
        pestañaSeriesParalelo = ttk.Frame(notebook)

        notebook.add(pestañaColores, text="Colores de Resistencia")
        notebook.add(pestañaSeriesParalelo, text="Serie y Paralelo")

        self._construirPestañaColores(pestañaColores)
        self._construirPestañaSeriesParalelo(pestañaSeriesParalelo)

    # ---------- Pestaña 1: colores ----------
    def _construirPestañaColores(self, contenedor):
        tk.Label(
            contenedor, text="Ingresa el valor de la resistencia (Ω):",
            font=("Segoe UI", 11)
        ).pack(pady=(20, 0))
        tk.Label(
            contenedor, text="De 10 Ω a 1,000,000,000 Ω, con dos cifras y ceros (ej. 160, 4700, 5800)",
            font=("Segoe UI", 9), fg="#555555"
        ).pack(pady=(0, 5))

        self.entradaValorResistencia = tk.Entry(contenedor, font=("Segoe UI", 11), width=20)
        self.entradaValorResistencia.pack(pady=5)

        tk.Button(
            contenedor, text="Calcular colores",
            command=self._calcularColores, bg="#FF7A00", fg="white",
            font=("Segoe UI", 10, "bold")
        ).pack(pady=10)

        self.canvasResistencia = tk.Canvas(contenedor, width=560, height=160, bg="white",
                                           highlightthickness=1, highlightbackground="#CCCCCC")
        self.canvasResistencia.pack(pady=10)

        self.etiquetaResultadoColores = tk.Label(
            contenedor, text="", font=("Segoe UI", 11), justify="left"
        )
        self.etiquetaResultadoColores.pack(pady=10)

        self._dibujarResistenciaBase()

    # Dibuja la resistencia y pinta sus bandas en el Canvas
    def _dibujarResistenciaBase(self, bandas=None):
        """Dibuja el cuerpo de la resistencia y, si recibe el arreglo de
        bandas, pinta las tres franjas de color."""
        canvas = self.canvasResistencia
        canvas.delete("all")

        canvas.create_line(20, 80, 130, 80, width=4, fill="#888888")
        canvas.create_line(430, 80, 540, 80, width=4, fill="#888888")
        canvas.create_rectangle(130, 40, 430, 120, fill="#E8C79A", outline="#A67C52", width=2)

        if bandas:
            posiciones = [190, 250, 310]           # arreglo con la x de cada banda
            for i in range(len(bandas)):
                nombreColor, colorHex = bandas[i]
                x = posiciones[i]
                canvas.create_rectangle(x, 40, x + 20, 120, fill=colorHex, outline="")
                canvas.create_text(x + 10, 135, text=nombreColor, font=("Segoe UI", 8))

    # Botón "Calcular colores": valida, crea la Resistencia y muestra los colores (R1)
    def _calcularColores(self):
        textoValor = self.entradaValorResistencia.get().strip()
        if not textoValor.isdigit():
            messagebox.showerror("Valor inválido", "Ingresa un número entero positivo en ohmios.")
            return

        try:
            resistencia = Resistencia(int(textoValor))
            bandas = resistencia.obtenerBandasDeColor()
        except ValueError as error:
            messagebox.showerror("Error", str(error))
            return

        self._dibujarResistenciaBase(bandas)

        texto = (
            f"Primera banda:   {bandas[0][0]}\n"
            f"Segunda banda:   {bandas[1][0]}\n"
            f"Multiplicador:   {bandas[2][0]}"
        )
        self.etiquetaResultadoColores.config(text=texto)

    # ---------- Pestaña 2: serie y paralelo ----------
    def _construirPestañaSeriesParalelo(self, contenedor):
        tk.Label(
            contenedor, text="Cantidad de resistencias a generar (n):",
            font=("Segoe UI", 11)
        ).pack(pady=(20, 5))

        self.entradaCantidad = tk.Entry(contenedor, font=("Segoe UI", 11), width=20)
        self.entradaCantidad.pack(pady=5)

        tk.Button(
            contenedor, text="Generar y calcular",
            command=self._generarYCalcular, bg="#FF7A00", fg="white",
            font=("Segoe UI", 10, "bold")
        ).pack(pady=10)

        marcoLista = tk.Frame(contenedor)
        marcoLista.pack(pady=5, fill="both", expand=False)

        tk.Label(marcoLista, text="Resistencias generadas (elementos del arreglo):",
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")

        scrollbar = tk.Scrollbar(marcoLista)
        scrollbar.pack(side="right", fill="y")

        self.listboxValores = tk.Listbox(marcoLista, width=70, height=8,
                                         yscrollcommand=scrollbar.set)
        self.listboxValores.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.listboxValores.yview)

        self.etiquetaResultadoSerieParalelo = tk.Label(
            contenedor, text="", font=("Segoe UI", 11, "bold"), justify="left"
        )
        self.etiquetaResultadoSerieParalelo.pack(pady=15)

    # Botón "Generar y calcular": crea el arreglo y muestra Rts, suma de inversos y Rtp (R2, R3)
    def _generarYCalcular(self):
        textoCantidad = self.entradaCantidad.get().strip()
        if not textoCantidad.isdigit() or int(textoCantidad) <= 0:
            messagebox.showerror("Valor inválido", "Ingresa un número entero positivo para n.")
            return

        n = int(textoCantidad)

        try:
            generador = GeneradorResistencias(n)
        except ValueError as error:
            messagebox.showerror("Error", str(error))
            return

        self.listboxValores.delete(0, tk.END)
        for i in range(generador.cantidad):
            valor = generador.obtenerResistencia(i)
            colores = Resistencia(valor).obtenerNombresDeColores()
            self.listboxValores.insert(tk.END, f"[{i}]  R{i + 1} = {valor:,} Ω   ({colores})")

        totalSerie = generador.calcularTotalSerie()
        sumaInversos = generador.calcularSumaInversos()
        totalParalelo = generador.calcularTotalParalelo()

        texto = (
            f"Rts (Serie)          = {totalSerie:,} Ω\n"
            f"Σ 1/Ri               = {sumaInversos:.10f}\n"
            f"Rtp (Paralelo)       = {totalParalelo:,.4f} Ω"
        )
        self.etiquetaResultadoSerieParalelo.config(text=texto)



# ======================================================================
#  5. PROGRAMA PRINCIPAL
# ======================================================================
def main():
    raiz = tk.Tk()
    AplicacionResistencia(raiz)
    raiz.mainloop()


# Punto de entrada: solo se ejecuta si se corre este archivo directamente
if __name__ == "__main__":
    main()

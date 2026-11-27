import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from enum import Enum


class TipoCargo(Enum):
    DIRECTIVO = "Directivo"
    ESTRATEGICO = "Estratégico"
    OPERATIVO = "Operativo"


class TipoGenero(Enum):
    MASCULINO = "Masculino"
    FEMENINO = "Femenino"


class Empleado:
    def __init__(
        self,
        nombre: str,
        apellidos: str,
        cargo: TipoCargo,
        genero: TipoGenero,
        salario_dia: float,
        dias_trabajados: int,
        otros_ingresos: float,
        pagos_salud: float,
        aporte_pensiones: float,
    ):
        self.nombre = nombre
        self.apellidos = apellidos
        self.cargo = cargo
        self.genero = genero
        self.salario_dia = salario_dia
        self.dias_trabajados = dias_trabajados
        self.otros_ingresos = otros_ingresos
        self.pagos_salud = pagos_salud
        self.aporte_pensiones = aporte_pensiones

    def calcular_nomina(self) -> float:
        return (
            (self.salario_dia * self.dias_trabajados)
            + self.otros_ingresos
            - self.pagos_salud
            - self.aporte_pensiones
        )


class ListaEmpleados:
    def __init__(self):
        self.lista: list[Empleado] = []
        self.total_nomina: float = 0.0

    def agregar_empleado(self, empleado: Empleado) -> None:
        self.lista.append(empleado)

    def calcular_total_nomina(self) -> float:
        self.total_nomina = sum(emp.calcular_nomina() for emp in self.lista)
        return self.total_nomina

    def obtener_matriz(self) -> list[tuple[str, str, str]]:
        datos = []
        self.total_nomina = 0.0
        for emp in self.lista:
            sueldo = emp.calcular_nomina()
            datos.append((emp.nombre, emp.apellidos, f"{sueldo:,.2f}"))
            self.total_nomina += sueldo
        return datos

    def convertir_texto(self) -> str:
        lineas = []
        for emp in self.lista:
            lineas.append(
                f"Nombre = {emp.nombre}\n"
                f"Apellidos = {emp.apellidos}\n"
                f"Cargo = {emp.cargo.name}\n"
                f"Género = {emp.genero.name}\n"
                f"Salario por día = ${emp.salario_dia:,.2f}\n"
                f"Días trabajados = {emp.dias_trabajados}\n"
                f"Otros ingresos = ${emp.otros_ingresos:,.2f}\n"
                f"Pagos salud = ${emp.pagos_salud:,.2f}\n"
                f"Aportes pensiones = ${emp.aporte_pensiones:,.2f}\n"
                f"Salario mensual = ${emp.calcular_nomina():,.2f}\n"
                f"---------"
            )
        lineas.append(f"Total nómina = ${self.calcular_total_nomina():,.2f}")
        return "\n".join(lineas)


class VentanaAgregarEmpleado(tk.Toplevel):
    def __init__(self, master, lista: ListaEmpleados):
        super().__init__(master)
        self.lista = lista
        self.title("Agregar Empleado")
        self.geometry("340x400")
        self.resizable(False, False)
        self._construir_interfaz()

    def _construir_interfaz(self):
        frame = ttk.Frame(self, padding=15)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Nombre:").grid(row=0, column=0, sticky="w", pady=4)
        self.campo_nombre = ttk.Entry(frame, width=22)
        self.campo_nombre.grid(row=0, column=1, pady=4)

        ttk.Label(frame, text="Apellidos:").grid(row=1, column=0, sticky="w", pady=4)
        self.campo_apellidos = ttk.Entry(frame, width=22)
        self.campo_apellidos.grid(row=1, column=1, pady=4)

        ttk.Label(frame, text="Cargo:").grid(row=2, column=0, sticky="w", pady=4)
        self.campo_cargo = ttk.Combobox(
            frame,
            values=[c.value for c in TipoCargo],
            state="readonly",
            width=19,
        )
        self.campo_cargo.current(0)
        self.campo_cargo.grid(row=2, column=1, pady=4)

        ttk.Label(frame, text="Género:").grid(row=3, column=0, sticky="nw", pady=4)
        self.var_genero = tk.StringVar(value=TipoGenero.MASCULINO.value)
        frame_genero = ttk.Frame(frame)
        frame_genero.grid(row=3, column=1, sticky="w", pady=4)
        ttk.Radiobutton(
            frame_genero, text="Masculino", variable=self.var_genero, value=TipoGenero.MASCULINO.value
        ).pack(anchor="w")
        ttk.Radiobutton(
            frame_genero, text="Femenino", variable=self.var_genero, value=TipoGenero.FEMENINO.value
        ).pack(anchor="w")

        ttk.Label(frame, text="Salario por día:").grid(row=4, column=0, sticky="w", pady=4)
        self.campo_salario = ttk.Entry(frame, width=22)
        self.campo_salario.grid(row=4, column=1, pady=4)

        ttk.Label(frame, text="Días trabajados al mes:").grid(row=5, column=0, sticky="w", pady=4)
        self.campo_dias = ttk.Spinbox(frame, from_=1, to=31, width=8)
        self.campo_dias.set(30)
        self.campo_dias.grid(row=5, column=1, sticky="w", pady=4)

        ttk.Label(frame, text="Otros ingresos:").grid(row=6, column=0, sticky="w", pady=4)
        self.campo_otros = ttk.Entry(frame, width=22)
        self.campo_otros.grid(row=6, column=1, pady=4)

        ttk.Label(frame, text="Pagos por salud:").grid(row=7, column=0, sticky="w", pady=4)
        self.campo_salud = ttk.Entry(frame, width=22)
        self.campo_salud.grid(row=7, column=1, pady=4)

        ttk.Label(frame, text="Aportes pensiones:").grid(row=8, column=0, sticky="w", pady=4)
        self.campo_pensiones = ttk.Entry(frame, width=22)
        self.campo_pensiones.grid(row=8, column=1, pady=4)

        frame_botones = ttk.Frame(frame)
        frame_botones.grid(row=9, column=0, columnspan=2, pady=15)
        ttk.Button(frame_botones, text="Agregar", command=self._anadir_empleado).pack(side="left", padx=8)
        ttk.Button(frame_botones, text="Borrar", command=self._limpiar_campos).pack(side="left", padx=8)

    def _limpiar_campos(self):
        self.campo_nombre.delete(0, tk.END)
        self.campo_apellidos.delete(0, tk.END)
        self.campo_salario.delete(0, tk.END)
        self.campo_dias.set(30)
        self.campo_otros.delete(0, tk.END)
        self.campo_salud.delete(0, tk.END)
        self.campo_pensiones.delete(0, tk.END)

    def _anadir_empleado(self):
        nombre = self.campo_nombre.get().strip()
        apellidos = self.campo_apellidos.get().strip()
        if not nombre or not apellidos:
            messagebox.showerror("Error", "Debe ingresar nombre y apellidos.", parent=self)
            return

        try:
            cargo = TipoCargo(self.campo_cargo.get())
            genero = TipoGenero(self.var_genero.get())
            salario = float(self.campo_salario.get())
            dias = int(self.campo_dias.get())
            if not (1 <= dias <= 31):
                raise ValueError
            otros = float(self.campo_otros.get())
            salud = float(self.campo_salud.get())
            pensiones = float(self.campo_pensiones.get())

            empleado = Empleado(nombre, apellidos, cargo, genero, salario, dias, otros, salud, pensiones)
            self.lista.agregar_empleado(empleado)

            messagebox.showinfo("Mensaje", "El empleado ha sido agregado.", parent=self)
            self._limpiar_campos()
        except ValueError:
            messagebox.showerror("Error", "Campo nulo o error en formato de número.", parent=self)


class VentanaNomina(tk.Toplevel):
    def __init__(self, master, lista: ListaEmpleados):
        super().__init__(master)
        self.lista = lista
        self.title("Nómina de Empleados")
        self.geometry("420x280")
        self.resizable(False, False)
        self._construir_interfaz()

    def _construir_interfaz(self):
        frame = ttk.Frame(self, padding=15)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Lista de empleados:").pack(anchor="w", pady=(0, 6))

        columnas = ("nombre", "apellidos", "sueldo")
        tabla = ttk.Treeview(frame, columns=columnas, show="headings", height=7)
        tabla.heading("nombre", text="NOMBRE")
        tabla.heading("apellidos", text="APELLIDOS")
        tabla.heading("sueldo", text="SUELDO")
        tabla.column("nombre", width=120)
        tabla.column("apellidos", width=130)
        tabla.column("sueldo", width=110, anchor="e")

        for fila in self.lista.obtener_matriz():
            tabla.insert("", tk.END, values=fila)

        tabla.pack(fill="x")

        ttk.Label(
            frame,
            text=f"Total nómina mensual = $ {self.lista.total_nomina:,.2f}",
            font=("TkDefaultFont", 10, "bold"),
        ).pack(anchor="w", pady=(12, 0))


class VentanaPrincipal(tk.Tk):
    def __init__(self):
        super().__init__()
        self.empleados = ListaEmpleados()
        self.title("Nómina")
        self.geometry("300x340")
        self.resizable(False, False)
        self._construir_menu()

    def _construir_menu(self):
        barra_menu = tk.Menu(self)
        menu_opciones = tk.Menu(barra_menu, tearoff=0)
        menu_opciones.add_command(label="Agregar empleado", command=self._abrir_agregar_empleado)
        menu_opciones.add_command(label="Calcular nómina", command=self._abrir_nomina)
        menu_opciones.add_separator()
        menu_opciones.add_command(label="Guardar archivo", command=self._guardar_archivo)

        barra_menu.add_cascade(label="Menú", menu=menu_opciones)
        self.config(menu=barra_menu)

    def _abrir_agregar_empleado(self):
        VentanaAgregarEmpleado(self, self.empleados)

    def _abrir_nomina(self):
        VentanaNomina(self, self.empleados)

    def _guardar_archivo(self):
        directorio = filedialog.askdirectory(title="Seleccionar carpeta para guardar Nómina.txt")
        if not directorio:
            return
        ruta_archivo = os.path.join(directorio, "Nómina.txt")
        try:
            with open(ruta_archivo, "w", encoding="utf-8") as archivo:
                archivo.write(self.empleados.convertir_texto())
            messagebox.showinfo(
                "Mensaje",
                f"El archivo de la nómina Nómina.txt se ha creado en:\n{directorio}",
            )
        except OSError as e:
            messagebox.showerror("Error", f"No se pudo guardar el archivo:\n{e}")


if __name__ == "__main__":
    app = VentanaPrincipal()
    app.mainloop()
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime, date
from typing import Optional


class Huesped:
    def __init__(self, nombres: str, apellidos: str, documento_identidad: int):
        self.nombres = nombres
        self.apellidos = apellidos
        self.documento_identidad = documento_identidad
        self.fecha_ingreso: Optional[date] = None
        self.fecha_salida: Optional[date] = None

    def obtener_dias_alojamiento(self) -> int:
        if self.fecha_ingreso and self.fecha_salida:
            return (self.fecha_salida - self.fecha_ingreso).days
        return 0


class Habitacion:
    def __init__(self, numero_habitacion: int, disponible: bool, precio_dia: float):
        self.numero_habitacion = numero_habitacion
        self.disponible = disponible
        self.precio_dia = precio_dia
        self.huesped: Optional[Huesped] = None


class Hotel:
    def __init__(self):
        self.lista_habitaciones: list[Habitacion] = []
        for i in range(1, 6):
            self.lista_habitaciones.append(Habitacion(i, True, 120000.0))
        for i in range(6, 11):
            self.lista_habitaciones.append(Habitacion(i, True, 160000.0))

    def buscar_habitacion(self, numero: int) -> Optional[Habitacion]:
        for hab in self.lista_habitaciones:
            if hab.numero_habitacion == numero:
                return hab
        return None

    def buscar_fecha_ingreso_habitacion(self, numero: int) -> str:
        hab = self.buscar_habitacion(numero)
        if hab and hab.huesped and hab.huesped.fecha_ingreso:
            return hab.huesped.fecha_ingreso.strftime("%Y-%m-%d")
        return ""

    def buscar_habitacion_ocupada(self, numero: int) -> bool:
        hab = self.buscar_habitacion(numero)
        return hab is not None and not hab.disponible


class VentanaHabitaciones(tk.Toplevel):
    def __init__(self, master, hotel: Hotel):
        super().__init__(master)
        self.hotel = hotel
        self.title("Habitaciones")
        self.geometry("650x240")
        self.resizable(False, False)
        self._construir_interfaz()

    def _construir_interfaz(self):
        frame_grid = ttk.Frame(self, padding=15)
        frame_grid.pack(fill="both", expand=True)

        for idx, hab in enumerate(self.hotel.lista_habitaciones):
            fila = (idx // 5) * 2
            col = idx % 5
            ttk.Label(
                frame_grid,
                text=f"Habitación {hab.numero_habitacion}",
                font=("TkDefaultFont", 9, "bold"),
            ).grid(row=fila, column=col, padx=18, pady=(8, 0))

            estado = "Disponible" if hab.disponible else "No disponible"
            ttk.Label(frame_grid, text=estado).grid(row=fila + 1, column=col, padx=18, pady=(0, 12))

        frame_inferior = ttk.Frame(self, padding=(15, 0, 15, 15))
        frame_inferior.pack(fill="x")

        ttk.Label(frame_inferior, text="Habitación a reservar:").pack(side="left", padx=(140, 8))
        self.campo_habitacion = ttk.Spinbox(frame_inferior, from_=1, to=10, width=6)
        self.campo_habitacion.set(1)
        self.campo_habitacion.pack(side="left", padx=8)
        ttk.Button(frame_inferior, text="Aceptar", command=self._seleccionar_habitacion).pack(side="left", padx=8)

    def _seleccionar_habitacion(self):
        try:
            numero = int(self.campo_habitacion.get())
            if not (1 <= numero <= 10):
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Seleccione un número de habitación válido (1-10).", parent=self)
            return

        if not self.hotel.buscar_habitacion_ocupada(numero):
            self.destroy()
            VentanaIngreso(self.master, self.hotel, numero)
        else:
            messagebox.showerror("Error", "La habitación está ocupada.", parent=self)


class VentanaIngreso(tk.Toplevel):
    def __init__(self, master, hotel: Hotel, numero_habitacion: int):
        super().__init__(master)
        self.hotel = hotel
        self.numero_habitacion = numero_habitacion
        self.title("Ingreso")
        self.geometry("330x260")
        self.resizable(False, False)
        self._construir_interfaz()

    def _construir_interfaz(self):
        frame = ttk.Frame(self, padding=15)
        frame.pack(fill="both", expand=True)

        ttk.Label(
            frame, text=f"Habitación: {self.numero_habitacion}", font=("TkDefaultFont", 10, "bold")
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))

        ttk.Label(frame, text="Fecha (aaaa-mm-dd):").grid(row=1, column=0, sticky="w", pady=4)
        self.campo_fecha = ttk.Entry(frame, width=18)
        self.campo_fecha.grid(row=1, column=1, pady=4)

        ttk.Label(frame, text="Huésped", font=("TkDefaultFont", 9, "bold")).grid(
            row=2, column=0, sticky="w", pady=(8, 2)
        )

        ttk.Label(frame, text="Nombre:").grid(row=3, column=0, sticky="w", pady=4)
        self.campo_nombre = ttk.Entry(frame, width=18)
        self.campo_nombre.grid(row=3, column=1, pady=4)

        ttk.Label(frame, text="Apellidos:").grid(row=4, column=0, sticky="w", pady=4)
        self.campo_apellidos = ttk.Entry(frame, width=18)
        self.campo_apellidos.grid(row=4, column=1, pady=4)

        ttk.Label(frame, text="Doc. Identidad:").grid(row=5, column=0, sticky="w", pady=4)
        self.campo_documento = ttk.Entry(frame, width=18)
        self.campo_documento.grid(row=5, column=1, pady=4)

        frame_botones = ttk.Frame(frame)
        frame_botones.grid(row=6, column=0, columnspan=2, pady=12)
        ttk.Button(frame_botones, text="Aceptar", command=self._registrar_ingreso).pack(side="left", padx=8)
        ttk.Button(frame_botones, text="Cancelar", command=self.destroy).pack(side="left", padx=8)

    def _registrar_ingreso(self):
        fecha_texto = self.campo_fecha.get().strip()
        nombre = self.campo_nombre.get().strip()
        apellidos = self.campo_apellidos.get().strip()
        doc_texto = self.campo_documento.get().strip()

        if not fecha_texto or not nombre or not apellidos or not doc_texto:
            messagebox.showerror("Error", "Todos los campos son obligatorios.", parent=self)
            return

        try:
            fecha = datetime.strptime(fecha_texto, "%Y-%m-%d").date()
        except ValueError:
            messagebox.showerror(
                "Error", "La fecha no está en el formato solicitado (aaaa-mm-dd).", parent=self
            )
            return

        try:
            documento = int(doc_texto)
        except ValueError:
            messagebox.showerror("Error", "El documento de identidad debe ser numérico.", parent=self)
            return

        hab = self.hotel.buscar_habitacion(self.numero_habitacion)
        if hab:
            huesped = Huesped(nombre, apellidos, documento)
            huesped.fecha_ingreso = fecha
            hab.huesped = huesped
            hab.disponible = False
            messagebox.showinfo("Mensaje", "El huésped ha sido registrado.", parent=self)
            self.destroy()


class VentanaSalida(tk.Toplevel):
    def __init__(self, master, hotel: Hotel, numero_habitacion: int):
        super().__init__(master)
        self.hotel = hotel
        self.habitacion = hotel.buscar_habitacion(numero_habitacion)
        self.title("Salida huéspedes")
        self.geometry("290x260")
        self.resizable(False, False)
        self._construir_interfaz()

    def _construir_interfaz(self):
        frame = ttk.Frame(self, padding=15)
        frame.pack(fill="both", expand=True)

        ttk.Label(
            frame, text=f"Habitación: {self.habitacion.numero_habitacion}", font=("TkDefaultFont", 10, "bold")
        ).grid(row=0, column=0, sticky="w", pady=4)

        fecha_ing = self.hotel.buscar_fecha_ingreso_habitacion(self.habitacion.numero_habitacion)
        ttk.Label(frame, text=f"Fecha de ingreso: {fecha_ing}").grid(row=1, column=0, sticky="w", pady=4)

        ttk.Label(frame, text="Fecha de salida (aaaa-mm-dd):").grid(row=2, column=0, sticky="w", pady=4)
        self.campo_fecha_salida = ttk.Entry(frame, width=22)
        self.campo_fecha_salida.grid(row=3, column=0, sticky="ew", pady=4)

        ttk.Button(frame, text="Calcular", command=self._calcular_pago).grid(row=4, column=0, sticky="ew", pady=6)

        self.lbl_dias = ttk.Label(frame, text="Cantidad de días: ")
        self.lbl_dias.grid(row=5, column=0, sticky="w", pady=4)

        self.lbl_total = ttk.Label(frame, text="Total: $")
        self.lbl_total.grid(row=6, column=0, sticky="w", pady=4)

        self.btn_registrar = ttk.Button(
            frame, text="Registrar Salida", command=self._registrar_salida, state="disabled"
        )
        self.btn_registrar.grid(row=7, column=0, sticky="ew", pady=(8, 0))

    def _calcular_pago(self):
        fecha_texto = self.campo_fecha_salida.get().strip()
        try:
            fecha_salida = datetime.strptime(fecha_texto, "%Y-%m-%d").date()
        except ValueError:
            messagebox.showerror(
                "Error", "La fecha no está en el formato solicitado (aaaa-mm-dd).", parent=self
            )
            return

        huesped = self.habitacion.huesped
        if huesped and huesped.fecha_ingreso < fecha_salida:
            huesped.fecha_salida = fecha_salida
            dias = huesped.obtener_dias_alojamiento()
            total = dias * self.habitacion.precio_dia
            self.lbl_dias.config(text=f"Cantidad de días: {dias}")
            self.lbl_total.config(text=f"Total: ${total:,.2f}")
            self.btn_registrar.config(state="normal")
        else:
            messagebox.showerror(
                "Error", "La fecha de salida debe ser mayor a la fecha de ingreso.", parent=self
            )

    def _registrar_salida(self):
        self.habitacion.huesped = None
        self.habitacion.disponible = True
        messagebox.showinfo("Mensaje", "Se ha registrado la salida del huésped.", parent=self)
        self.destroy()


class VentanaPrincipal(tk.Tk):
    def __init__(self, hotel: Hotel):
        super().__init__()
        self.hotel = hotel
        self.title("Hotel")
        self.geometry("300x340")
        self.resizable(False, False)
        self._construir_menu()

    def _construir_menu(self):
        barra_menu = tk.Menu(self)
        menu_opciones = tk.Menu(barra_menu, tearoff=0)
        menu_opciones.add_command(label="Consultar habitaciones", command=self._abrir_habitaciones)
        menu_opciones.add_command(label="Salida de huéspedes", command=self._abrir_salida_huesped)

        barra_menu.add_cascade(label="Menú", menu=menu_opciones)
        self.config(menu=barra_menu)

    def _abrir_habitaciones(self):
        VentanaHabitaciones(self, self.hotel)

    def _abrir_salida_huesped(self):
        entrada = simpledialog.askstring(
            "Salida de huéspedes", "Ingrese número de habitación (1-10):", parent=self
        )
        if entrada is None:
            return
        try:
            numero = int(entrada.strip())
        except ValueError:
            messagebox.showerror("Error", "Dato incorrecto. Debe ingresar un número entero.")
            return

        if not (1 <= numero <= 10):
            messagebox.showerror("Error", "El número de habitación debe estar entre 1 y 10.")
        elif self.hotel.buscar_habitacion_ocupada(numero):
            VentanaSalida(self, self.hotel, numero)
        else:
            messagebox.showerror("Error", "La habitación ingresada no está ocupada.")


if __name__ == "__main__":
    mi_hotel = Hotel()
    app = VentanaPrincipal(mi_hotel)
    app.mainloop()
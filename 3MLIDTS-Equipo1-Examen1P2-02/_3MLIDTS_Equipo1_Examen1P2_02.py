import tkinter as tk
from tkinter import messagebox
import mysql.connector
import serial
import datetime

try:
    conexion = mysql.connector.connect(
        host="localhost",
        user="root",
        password="alex1729",
        database="EXAPRACTICO2"
    )
    print("Conexion exitosa a MySQL")
except mysql.connector.Error as err:
    print("Error al conectar con MySQL:", err)

try:
    arduino = serial.Serial('COM6', 9600, timeout=1)
    conexion_estado = "Conectado al puerto COM6"
except:
    arduino = None
    conexion_estado = "No se pudo conectar al puerto COM6"

def validar_datos(usuario, fecha):
    if not usuario.isalpha():
        raise ValueError("El nombre solo debe contener letras.")
    try:
        datetime.datetime.strptime(fecha, "%Y-%m-%d")
    except ValueError:
        raise ValueError("La fecha debe tener el formato YYYY-MM-DD")

def guardar_datos():
    usuario = entryUsuario.get().strip()
    fecha = entryFecha.get().strip()
    try:
        validar_datos(usuario, fecha)
        cursor = conexion.cursor()
        cursor.execute("INSERT INTO Usuario (Nombre, Fecha) VALUES (%s, %s)", (usuario, fecha))
        conexion.commit()
        messagebox.showinfo("Exito", "Datos guardados correctamente en la base de datos.")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def encender_servo():
    if arduino:
        arduino.write(b'1')
        lblEstadoServo.config(text="Servo encendido manualmente")
    else:
        messagebox.showwarning("Advertencia", "No hay conexion con el puerto serial.")

def apagar_servo():
    if arduino:
        arduino.write(b'0')
        lblEstadoServo.config(text="Servo apagado")
    else:
        messagebox.showwarning("Advertencia", "No hay conexion con el puerto serial.")

def convertir_fahrenheit():
    try:
        celsius = float(entryCelsius.get())
        fahrenheit = (celsius * 9 / 5) + 32
        lblResultado.config(text=f"{celsius:.1f}C = {fahrenheit:.1f}F")
    except ValueError:
        messagebox.showerror("Error", "Ingrese una temperatura valida.")

def leer_temperatura():
    if arduino and arduino.in_waiting > 0:
        try:
            linea = arduino.readline().decode().strip()
            if "Temp:" in linea:
                temp = float(linea.split(":")[1])
                lblResultado.config(text=f"Temperatura actual: {temp:.2f} C")
                cursor = conexion.cursor()
                if temp >= 25:
                    arduino.write(b'1')
                    lblEstadoServo.config(text="Servo encendido (>=25C)")
                    cursor.execute(
                        "INSERT INTO Temperatura_ServoMotor (Temperatura_Inicial, Inicio_Servo) VALUES (%s, %s)",
                        (temp, 1))
                else:
                    arduino.write(b'0')
                    lblEstadoServo.config(text="Servo apagado (<25C)")
                    cursor.execute(
                        "INSERT INTO Temperatura_ServoMotor (Temperatura_Final, Final_Servo) VALUES (%s, %s)",
                        (temp, 1))
                conexion.commit()
        except:
            pass
    root.after(1000, leer_temperatura)

root = tk.Tk()
root.title("Control de Servomotor y Temperatura")
root.geometry("380x460")

lblTitulo = tk.Label(root, text="CONTROL DE TEMPERATURA Y SERVOMOTOR", font=("Arial", 10, "bold"))
lblTitulo.pack(pady=10)

tk.Label(root, text="Nombre:").pack()
entryUsuario = tk.Entry(root)
entryUsuario.pack(pady=5)

tk.Label(root, text="Fecha (YYYY-MM-DD):").pack()
entryFecha = tk.Entry(root)
entryFecha.pack(pady=5)

btnGuardar = tk.Button(root, text="Guardar usuario", command=guardar_datos)
btnGuardar.pack(pady=10)

lblTemp = tk.Label(root, text="Temperatura actual:")
lblTemp.pack()
entryCelsius = tk.Entry(root)
entryCelsius.pack(pady=5)

btnConvertir = tk.Button(root, text="Convertir a Fahrenheit", command=convertir_fahrenheit)
btnConvertir.pack(pady=5)

lblResultado = tk.Label(root, text="", font=("Arial", 10))
lblResultado.pack(pady=10)

lblConexion = tk.Label(root, text=f"Estado de conexion: {conexion_estado}")
lblConexion.pack(pady=5)

tk.Label(root, text="Control del servomotor:").pack(pady=5)

btnEncender = tk.Button(root, text="Encender", command=encender_servo)
btnEncender.pack(pady=3)

btnApagar = tk.Button(root, text="Apagar", command=apagar_servo)
btnApagar.pack(pady=3)

lblEstadoServo = tk.Label(root, text="Servo apagado")
lblEstadoServo.pack(pady=5)

leer_temperatura()
root.mainloop()

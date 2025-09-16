import requests
import base64

API_URL = "http://127.0.0.1:5000"


def registrar_usuario():
    usuario = input("Usuario: ")
    contraseña = input("Contraseña: ")
    response = requests.post(
        f"{API_URL}/registro",
        json={"usuario": usuario, "contraseña": contraseña}
    )
    print(response.json())


def login():
    usuario = input("Usuario: ")
    contraseña = input("Contraseña: ")
    response = requests.post(
        f"{API_URL}/login",
        json={"usuario": usuario, "contraseña": contraseña}
    )
    print(response.json())
    if response.status_code == 200:
        return usuario, contraseña
    return None, None


def crear_tarea(usuario, contraseña):
    titulo = input("Título de la tarea: ")
    auth_str = f"{usuario}:{contraseña}"
    auth_bytes = auth_str.encode("utf-8")
    auth_b64 = base64.b64encode(auth_bytes).decode("utf-8")
    headers = {"Authorization": f"Basic {auth_b64}"}
    response = requests.post(
        f"{API_URL}/tareas",
        headers=headers,
        json={"titulo": titulo}
    )
    print(response.json())


def ver_tareas(usuario, contraseña):
    auth_str = f"{usuario}:{contraseña}"
    auth_bytes = auth_str.encode("utf-8")
    auth_b64 = base64.b64encode(auth_bytes).decode("utf-8")
    headers = {"Authorization": f"Basic {auth_b64}"}
    response = requests.get(f"{API_URL}/tareas", headers=headers)
    print(response.text)


def main():
    while True:
        print("\n1) Registrar usuario")
        print("2) Iniciar sesión")
        print("3) Salir")
        opcion = input("Elegí una opción: ")

        if opcion == "1":
            registrar_usuario()
        elif opcion == "2":
            usuario, contraseña = login()
            if usuario:
                while True:
                    print("\n1) Crear tarea")
                    print("2) Ver tareas")
                    print("3) Cerrar sesión")
                    sub_opcion = input("Elegí una opción: ")

                    if sub_opcion == "1":
                        crear_tarea(usuario, contraseña)
                    elif sub_opcion == "2":
                        ver_tareas(usuario, contraseña)
                    elif sub_opcion == "3":
                        break
                    else:
                        print("Opción inválida")
        elif opcion == "3":
            print("Saliendo...")
            break
        else:
            print("Opción inválida")


if __name__ == "__main__":
    main()

---
name: planificar-proyecto
description: Crea un proyecto de siq-proyecto, o le añade actividades, a partir de una descripción en palabras. Úsala cuando el usuario cuente las actividades de un proyecto, sus duraciones o qué va antes de qué.
---

# Crear un proyecto por chat

Usa las herramientas del servidor `siq-proyecto`. No edites el YAML.

1. Carga el proyecto con `cargar_proyecto`; si no existe, se crea vacío. Si el usuario no dice el nombre, pregúntaselo.
2. Antes de crear nada, escribe una tabla con cada actividad: id (A, B, C…), nombre, duración en días y precedentes. Después pide al usuario que la confirme.
   - Duraciones en días. Si te dan semanas o meses, pregunta cuántos días son.
   - Precedentes: solo los que el usuario ha dicho. Si una precedencia no está clara, pregunta.
   - No añadas actividades que el usuario no haya mencionado.
3. Crea las actividades con `modificar_actividad`, primero las que no tienen precedentes.
4. Si una herramienta devuelve `error`, explícaselo al usuario y pregúntale cómo corregirlo. No cambies otros datos para que pase.
5. Al terminar, llama a `validar_proyecto` y enseña el proyecto con `ver_proyecto`, en una tabla.
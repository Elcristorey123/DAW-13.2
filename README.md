UNIVERSIDAD NACIONAL DEL CENTRO DEL PERÚ
FACULTAD DE INGENIERÍA DE SISTEMAS
PRÁCTICA SEMANA 13: DISEÑO DE APIS RESTFUL CON DJANGO REST FRAMEWORK
Asignatura: Desarrollo de Aplicaciones Web (IS093A)
Fecha: 26 de noviembre de 2026
Estudiante: Sánchez Cueva Jefferson Sebastián
Código de Estudiante: 2022200428K
Repositorio GitHub: https://github.com/Elcristorey123/DAW-13.2
1. Introducción
  El presente informe detalla la implementación de una API RESTful utilizando Django REST Framework (DRF) bajo el patrón de arquitectura MVC (Modelo-Vista-Controlador). El proyecto aborda dos casos de estudio independientes: un Sistema de Gestión de Biblioteca Universitaria para la UNCP y una Plataforma de E-commerce de productos tecnológicos ("TecnoMarket Perú").
  Ambos sistemas fueron desarrollados bajo un mismo proyecto modular de Django, aplicando conceptos avanzados de serialización, enrutamiento automático, seguridad, filtrado y documentación automatizada, cumpliendo con los estándares modernos para la construcción de servicios web escalables.
2. Arquitectura de la API
    El proyecto se estructuró de manera modular para separar las responsabilidades de cada caso de estudio:
    •	config/: Contiene la configuración global del proyecto, incluyendo variables de entorno, configuración de CORS, throttling, instalación de aplicaciones y el enrutador principal.
    •	apps/biblioteca/: Aplicación dedicada a la gestión de usuarios, autores, libros y préstamos.
    •	apps/tienda/: Aplicación dedicada al catálogo de productos, categorías y reseñas de la tienda tecnológica.
    •	docs/: Carpeta destinada a la documentación del proyecto.
    La API expone sus recursos a través de rutas RESTful estándar (ej. /api/libros/, /api/productos/) gestionadas mediante DefaultRouter.
3. Desarrollo del Caso 1: Sistema de Gestión de Biblioteca
    3.1. Serialización Avanzada
      Se implementaron serializadores (ModelSerializer y HyperlinkedModelSerializer) que incluyen:
      •	Campos calculados: La propiedad disponible en libros (retorna True si el stock es mayor a 0) y el cálculo de dias_restantes y multa en los préstamos.
      •	Serialización anidada (Nested): El serializer de Libro incluye el objeto completo del Autor (nombre, nacionalidad, biografía).
      •	HATEOAS: Uso de HyperlinkedIdentityField para generar la URL del recurso detallado.
      •	Validaciones cruzadas: En el serializer de Prestamo, se valida que el usuario no exceda el límite de 5 préstamos activos y que el libro tenga stock disponible antes de realizar la transacción, descontando el stock automáticamente en el método create.
    3.2. ViewSets y Enrutamiento
      Se utilizaron ModelViewSet para manejar el CRUD completo de libros, préstamos y usuarios.
      •	Acciones personalizadas (@action):
      o	En PrestamoViewSet: POST /api/prestamos/{id}/devolver/ para marcar un préstamo como devuelto y reincorporar el stock, y GET /api/prestamos/vencidos/ para listar los retrasos.
      o	En UsuarioViewSet: GET /api/usuarios/perfil/ para obtener los datos del usuario autenticado.
    3.3. Permisos Personalizados
      Se crearon clases de permisos en permissions.py:
      •	IsAdminOrReadOnly: Permite lectura pública pero restringe la escritura a administradores.
      •	PuedeCrearPrestamo: Permiso personalizado que valida si el usuario tiene el rol de bibliotecario o docente para registrar un préstamo.
4. Desarrollo del Caso 2: Plataforma de E-commerce
    4.1. Catálogo de Productos
        La API de productos incluye lógica de negocio compleja a nivel de serialización:
        •	Campos calculados: precio_con_descuento (aplica el porcentaje de descuento sobre el precio base) y rating_promedio (calcula el promedio de las calificaciones de las reseñas asociadas).
        •	Optimización de consultas: Uso de select_related('categoria') en la vista para evitar el problema de consultas N+1 al traer relaciones foráneas.
        •	JSONField: Uso de campos JSON nativos de PostgreSQL/SQLite para almacenar las especificaciones técnicas del producto de forma dinámica.
    4.2. Reseñas y Calificaciones
        •	Se implementó un ViewSet para las reseñas, donde la creación automática asigna el usuario autenticado que realiza la petición (perform_create), evitando la suplantación de identidad.
        •	Filtrado: Se configuró una clase ProductoFilter que permite filtrar productos por categoría y disponibilidad mediante parámetros de consulta (ej. ?disponible=true).
5. Características Transversales de la API
    5.1. Paginación, Filtrado y Búsqueda
        Se configuró DRF para utilizar PageNumberPagination de forma global (20 ítems por página). Se implementaron los tres backends de filtrado estándar:
        •	DjangoFilterBackend para filtros exactos por campos específicos (ej. año, categoría).
        •	SearchFilter para búsquedas de texto completo (ej. buscar por título de libro o nombre de producto).
        •	OrderingFilter para ordenamiento dinámico (ej. ?ordering=-año).
    5.2. Seguridad y Autenticación
        •	TokenAuthentication: Se habilitó la autenticación basada en tokens para clientes externos y aplicaciones móviles, además de mantener SessionAuthentication para el panel de administración web.
        •	Throttling (Limitación de peticiones): Se configuraron tasas de throttling globales para prevenir ataques de fuerza bruta o scraping: AnonRateThrottle (100 req/hora) y UserRateThrottle (1000 req/hora).
        •	CORS: Se configuró django-cors-headers para permitir peticiones desde los dominios oficiales (campus.uncp.edu.pe, tecnomarket.pe) y permitir credenciales, asegurando la interoperabilidad con el frontend.
    5.3. Documentación Automática
        Se integró la librería drf-spectacular para generar el esquema OpenAPI 3.0. La documentación interactiva es accesible a través de Swagger UI en la ruta /api/docs/, permitiendo a desarrolladores externos probar los endpoints directamente desde el navegador, enviando parámetros y tokens de autorización.
    5.4. Población de Datos (Seeding)
        Para facilitar las pruebas y demostraciones, se desarrolló un comando de gestión personalizado (python manage.py seed) que utiliza la librería Faker para poblar la base de datos con registros aleatorios pero realistas de autores, libros, categorías y productos.
6. Flujo de Trabajo y Control de Versiones
    El código fuente se encuentra alojado en el repositorio oficial de GitHub. Aunque el desarrollo fue individual, se aplicaron rigurosamente las buenas prácticas de la metodología Git Flow:
    •	Uso de ramas para el desarrollo de características específicas (feature/biblioteca, feature/tienda).
    •	Mensajes de commit siguiendo el estándar de Conventional Commits (ej. feat:, fix:, docs:).
    •	Integración mediante Pull Requests simulados hacia la rama develop antes de la fusión final a main.
7. Conclusiones
    1.	Eficiencia del Framework: Django REST Framework demostró ser altamente eficiente para construir APIs robustas. El uso de ViewSets y Routers eliminó la necesidad de escribir código repetitivo (boilerplate) para las operaciones CRUD.
    2.	Seguridad Granular: El sistema de permisos basado en clases permite definir reglas de negocio complejas a nivel de objeto y de vista, garantizando la integridad de los datos (como el límite de préstamos o la autoría de una reseña).
    3.	Escalabilidad y Documentación: La inclusión de CORS y Throttling prepara la API para su consumo desde múltiples clientes (móvil, web). La documentación con OpenAPI 3.0 es un factor crítico para la interoperabilidad y la adopción por parte de terceros desarrolladores.


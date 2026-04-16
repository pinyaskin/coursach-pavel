1. Название проекта
Онлайн-магазин «ShopEasy»
2. Цель разработки
Создать информационную систему для управления товарным каталогом, оформлением заказов, учётом запасов, оплатой и доставкой, обеспечивающую удобный пользовательский интерфейс для покупателей и инструменты администрирования для персонала.
3. Задачи
	•	Организация хранения данных о товарах, категориях и поставщиках.
	•	Учет остатков на складе и управление поступлениями/списаниями.
	•	Обеспечение процесса оформления и обработки заказов (корзина → оплата → отгрузка).
	•	Хранение истории оплат и статусов доставки.
	•	Реализация отзывов и рейтингов товаров.
	•	Разграничение прав доступа (покупатель / менеджер / администратор).
4. Описание выполняемых системой функций
	•	Регистрация и управление аккаунтом покупателя (профиль, адреса доставки).
	•	Просмотр каталога товаров (по категориям, фильтры, поиск).
	•	Добавление товаров в корзину и оформление заказа.
	•	Обработка платежей (регистрация платежа, статус).
	•	Формирование отгрузок и отслеживание статуса доставки.
	•	Управление остатками на складе и приходными накладными.
	•	Ведение карточек товаров (описание, характеристики, фотографии).
	•	Модерация и просмотр отзывов/оценок.
	•	Генерация отчетов по продажам и остаткам.

5. Концептуальная модель (сущности и ключевые атрибуты)
(уровень «высокоуровневых» сущностей — семантическая модель)
	•	Покупатель (Customer): CustomerID, ФИО, Email, Телефон, ПарольHash, ДатаРегистрации
	•	Адрес (Address): AddressID, CustomerID, Страна, Город, Улица, Дом, Квартира, ПочтовыйИндекс, Тип(доставка/платёж)Товар (Product): ProductID, Название, Описание, Цена, SKU, Вес, Бренд, Активность, SupplierID
	•	Категория (Category): CategoryID, Название, Описание, ParentCategoryIDПоставщик (Supplier): SupplierID, Название, КонтактноеЛицо, Телефон, Email, Адрес, AssignedEmployeeID
	•	Склад/Инвентарь (Inventory): StockID, ProductID, Количество, СкладЛокацияЗаказ (Order): OrderID, CustomerID, EmployeeID, ДатаЗаказа, СтатусЗаказа, Сумма
	•	ПозицияЗаказа (OrderItem): OrderItemID, OrderID, ProductID, Количество, ЦенаЗаЕд
	•	Оплата (Payment): PaymentID, OrderID, ProcessedByEmployeeID, PaymentMethod, СтатусПлатежа, ДатаПлатежа, Сумма
	•	Отгрузка (Shipment): ShipmentID, OrderID, ТранспортнаяКомпания, НомерТрекинга, СтатусДоставки, ДатаОтгрузки
	•	Отзыв (Review): ReviewID, ProductID, CustomerID, ModeratedByEmployeeID, Оценка, Текст, Дата, СтатусМодерации
	•	Сотрудник (Employee): EmployeeID, ФИО, Роль, Email, Телефон, Отдел, ДатаНайма, Активен
	•	ЛогИнвентаря (InventoryLog): LogID, ProductID, EmployeeID, SupplierID, ТипИзменения, КоличествоИзменение, Дата, ОтветственноеЛицо

Связи:
	•	Customer —< Address (1:N)
	•	Customer —< Order (1:N)
	•	Customer —< Review (1:N)
	•	Order —< OrderItem (1:N)
	•	Order —< Payment (1:0..1)
	•	Order —< Shipment (1:0..1)
	•	Product —< OrderItem (1:N)
	•	Product —< Review (1:N)
	•	Product —< Inventory (1:1 or 1:N)
	•	Product —< InventoryLog (1:N)
	•	Supplier —< Product (1:N)
	•	Supplier —< InventoryLog (1:N)
	•	Employee —< Order (1:N)
	•	Employee —< Payment (0..1:N)
	•	Employee —< Review (0..1:N)
	•	Employee —< Supplier (0..1:N)
	•	Employee —< InventoryLog (1:N)

6. Логическая модель БД (без применения нормализации)

	•	customers(CustomerID PK, FullName, Email, Phone, PasswordHash, RegistrationDate, DefaultAddress, OtherAddresses, Notes)
	•	products(ProductID PK, SKU, Name, Description, Price, CategoryName, CategoryPath, SupplierID, SupplierName, SupplierContact, StockQuantity, Weight, Brand, Images, Attributes)
	•	orders(OrderID PK, CustomerID, CustomerName, CustomerEmail, EmployeeID, EmployeeName, OrderDate, OrderStatus, Items, TotalAmount, PaymentMethod, PaymentStatus, PaymentDate, ShipmentCompany, TrackingNumber, ShipmentStatus, ShippingAddress, Notes)
	•	payments(PaymentID PK, OrderID, PaymentMethod, Amount, PaymentStatus, TransactionRef, PaymentDate, PayerName, PayerEmail, ProcessedByEmployeeID)
	•	inventory_log(LogID PK, ProductID, ProductName, ChangeType, QuantityChange, Date, Reference, EmployeeID, ResponsiblePerson, SupplierID)
	•	reviews(ReviewID PK, ProductID, ProductName, CustomerID, CustomerName, Rating, ReviewText, ReviewDate, ModerationStatus, ModeratedByEmployeeID)
	•	suppliers(SupplierID PK, SupplierName, ContactPerson, Phone, Email, Address, ProductList, AssignedEmployeeID, Notes)
	•	employees(EmployeeID PK, FullName, Role, Email, Phone, Department, HireDate, IsActive, Notes)

Комментарий: в этой модели таблицы содержат поля типа «список/текст», повторяющиеся группы (например, Items в заказе) и дублируют информацию (имя клиента в заказе, имя товара в логах и т.д.) — это сознательная денормализация, требуемая условием «логическая модель без применения нормализации».


7. Сущности, необходимые для выполнения функций системы (коротко)
Customer, Address, Product, Category, Supplier, Inventory, Order, OrderItem, Payment, Shipment, Review, Employee, InventoryLog (см. концептуальную модель)

8. Что не будет реализовано в рамках проекта
	•	Управление программой лояльности с накопительными бонусами (можно добавить позже).
	•	Поддержка мультивалютности и автоматической конвертации курсов.
	•	Полный CRM-функционал (карты взаимодействия с клиентами, история коммуникаций).
	•	Интеграция с внешними маркетплейсами (в рамках лабораторной — опционально).


1) ER-диаграмма БД
2) ER-диаграммы функций (каждая функция — мини-диаграмма с задействованными сущностями)
Функция A — «Регистрация и управление аккаунтом покупателя»
Задача: учет клиентов и их адресов
	•	Регистрация, вход, управление профилем
	•	Хранение адресов доставки и оплаты
Сущности: Customer —< AddressСвязи: Customer (1) — (0..N) AddressАтрибуты: см. Customer, Address


Функция B — «Просмотр каталога товаров»
Продажа товаров через сайт
	•	Поиск и фильтрация по категориям, брендам
	•	Отображение цен, описаний, наличия
Сущности: Product — Category — Supplier — InventoryСвязи: Category (1) — (0..N) Product; Supplier (1) — (0..N) Product; Product (1) — (0..N) Inventory


Функция C — «Оформление заказа»
Переход из выбора в заказ
	•	Формирование заказа из выбранных товаров
	•	Фиксация цен, расчет суммы
	•	Выбор адреса доставки
Сущности: Customer — Order — OrderItem — Product — Address (адрес доставки)Связи: Customer (1) — (0..N) Order; Order (1) — (1..N) OrderItem; OrderItem (N) — (1) Product; Order — Address (shippingAddress)

Функция D — «Оплата и учёт платежей»
Прием и учет платежей
	•	Интеграция с платежными системами
	•	Отслеживание статусов оплаты
	•	Обработка возвратов
Сущности: Order — Payment Связи: Order (1) — (0..1) Payment (или 1..N, если поддерживаем частичные платежи)

Функция E — «Отгрузка и отслеживание»
Организация отгрузки и отслеживания
	•	Создание отправлений с трекингом
	•	Назначение ответственных
	•	Обновление статусов доставки
Сущности: Order — Shipment — Employee (ответственный)Связи: Order (1) — (0..1) Shipment; Shipment — Employee (0..1)


Функция F — «Управление запасами»
Контроль остатков товаров
	•	Учет прихода и расхода
	•	Ведение истории движений
	•	Предотвращение недостач
Сущности: Product — Inventory — Supplier — InventoryLog (журнал)Связи: Product (1) — (0..N) Inventory; InventoryLog (N) ссылается на Product и (опционально) Order/ПриходнуюНакладную


Функция G — «Отзывы и рейтинги»
Сбор обратной связи от клиентов
	•	Рейтинги и текстовые отзывы
	•	Повышение доверия к товарам
	•	Анализ качества продукции
Сущности: Product — Review — CustomerСвязи: Product (1) — (0..N) Review; Customer (1) — (0..N) Review


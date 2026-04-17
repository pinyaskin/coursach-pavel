package shopeasy.unit.domain

import io.kotest.core.spec.style.StringSpec
import io.kotest.matchers.shouldBe
import shopeasy.domain.*
import java.math.BigDecimal
import java.time.LocalDate
import java.time.LocalDateTime

/**
 * Unit тесты для доменных моделей
 */
class DomainModelsTest : StringSpec({

    "Customer should be created with all fields" {
        val customer = Customer(
            customerId = 1,
            fullName = "Иван Петров",
            email = "ivan@example.com",
            phone = "+79991234567",
            passwordHash = "hashed_password",
            registrationDate = LocalDateTime.now()
        )

        customer.customerId shouldBe 1
        customer.fullName shouldBe "Иван Петров"
        customer.email shouldBe "ivan@example.com"
    }

    "Address should be created with all fields" {
        val address = Address(
            addressId = 1,
            customerId = 1,
            country = "Россия",
            city = "Москва",
            street = "ул. Пушкина",
            house = "10",
            apartment = "25",
            postalCode = "101000",
            addressType = AddressType.DELIVERY
        )

        address.addressId shouldBe 1
        address.city shouldBe "Москва"
        address.addressType shouldBe AddressType.DELIVERY
    }

    "Employee should be created with all fields" {
        val employee = Employee(
            employeeId = 1,
            fullName = "Менеджеров Менеджер",
            role = "manager",
            email = "manager@shopeasy.ru",
            phone = "+79990000000",
            department = "Продажи",
            hireDate = LocalDate.of(2024, 1, 15)
        )

        employee.employeeId shouldBe 1
        employee.role shouldBe "manager"
        employee.department shouldBe "Продажи"
    }

    "Product should be created with all fields" {
        val product = Product(
            productId = 1,
            sku = "PROD-001",
            name = "Смартфон XYZ",
            description = "Описание товара",
            price = BigDecimal("29990.00"),
            weight = BigDecimal("0.250"),
            brand = "BrandX",
            isActive = true,
            supplierId = 1,
            categoryId = 5
        )

        product.productId shouldBe 1
        product.sku shouldBe "PROD-001"
        product.price shouldBe BigDecimal("29990.00")
        product.isActive shouldBe true
    }

    "Order should be created with all fields" {
        val order = Order(
            orderId = 1,
            customerId = 1,
            orderDate = LocalDateTime.now(),
            orderStatus = "pending",
            totalAmount = BigDecimal("59980.00"),
            notes = "Доставить после 18:00"
        )

        order.orderId shouldBe 1
        order.orderStatus shouldBe "pending"
        order.totalAmount shouldBe BigDecimal("59980.00")
    }

    "OrderItem should be created with all fields" {
        val orderItem = OrderItem(
            orderItemId = 1,
            orderId = 1,
            productId = 5,
            quantity = 2,
            pricePerUnit = BigDecimal("29990.00")
        )

        orderItem.orderItemId shouldBe 1
        orderItem.quantity shouldBe 2
        orderItem.pricePerUnit shouldBe BigDecimal("29990.00")
    }

    "Payment should be created with all fields" {
        val payment = Payment(
            paymentId = 1,
            orderId = 1,
            paymentMethod = "card",
            paymentStatus = "pending",
            paymentDate = LocalDateTime.now(),
            amount = BigDecimal("59980.00")
        )

        payment.paymentId shouldBe 1
        payment.paymentMethod shouldBe "card"
        payment.amount shouldBe BigDecimal("59980.00")
    }

    "Review should be created with valid rating" {
        val review = Review(
            reviewId = 1,
            productId = 5,
            customerId = 1,
            rating = 5,
            reviewText = "Отличный товар!",
            reviewDate = LocalDateTime.now()
        )

        review.reviewId shouldBe 1
        review.rating shouldBe 5
        (review.rating >= 1 && review.rating <= 5) shouldBe true
    }

    "Inventory should be created with quantity" {
        val inventory = Inventory(
            inventoryId = 1,
            productId = 5,
            quantity = 100,
            warehouseLocation = "Склад А"
        )

        inventory.inventoryId shouldBe 1
        inventory.quantity shouldBe 100
    }

    "Wishlist should be created with customer and product" {
        val wishlist = Wishlist(
            wishlistId = 1,
            customerId = 1,
            productId = 5,
            addedDate = LocalDateTime.now()
        )

        wishlist.wishlistId shouldBe 1
        wishlist.customerId shouldBe 1
        wishlist.productId shouldBe 5
    }
})

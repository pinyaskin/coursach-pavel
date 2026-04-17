package shopeasy.repository

import io.micronaut.context.annotation.Primary
import jakarta.inject.Singleton
import javax.sql.DataSource
import shopeasy.domain.Customer
import java.sql.Connection
import java.sql.ResultSet

/**
 * Репозиторий для работы с покупателями (JDBC)
 */
@Singleton
@Primary
class CustomerRepository(private val dataSource: DataSource) {

    fun findByEmail(email: String): Customer? {
        return withConnection { conn ->
            val stmt = conn.prepareStatement("SELECT * FROM customers WHERE email = ?")
            stmt.setString(1, email)
            val rs = stmt.executeQuery()
            if (rs.next()) mapToCustomer(rs) else null
        }
    }

    fun findById(customerId: Int): Customer? {
        return withConnection { conn ->
            val stmt = conn.prepareStatement("SELECT * FROM customers WHERE customer_id = ?")
            stmt.setInt(1, customerId)
            val rs = stmt.executeQuery()
            if (rs.next()) mapToCustomer(rs) else null
        }
    }

    fun existsByEmail(email: String): Boolean {
        return withConnection { conn ->
            val stmt = conn.prepareStatement("SELECT 1 FROM customers WHERE email = ? LIMIT 1")
            stmt.setString(1, email)
            val rs = stmt.executeQuery()
            rs.next()
        }
    }

    fun create(
        email: String,
        passwordHash: String,
        fullName: String,
        phone: String?
    ): Customer {
        return withConnection { conn ->
            val stmt = conn.prepareStatement(
                "INSERT INTO customers (full_name, email, phone, password_hash) VALUES (?, ?, ?, ?)",
                java.sql.Statement.RETURN_GENERATED_KEYS
            )
            stmt.setString(1, fullName)
            stmt.setString(2, email)
            stmt.setString(3, phone)
            stmt.setString(4, passwordHash)
            stmt.executeUpdate()
            val rs = stmt.generatedKeys
            if (rs.next()) {
                Customer(
                    customerId = rs.getInt(1),
                    fullName = fullName,
                    email = email,
                    phone = phone,
                    passwordHash = passwordHash
                )
            } else {
                Customer(
                    fullName = fullName,
                    email = email,
                    phone = phone,
                    passwordHash = passwordHash
                )
            }
        }
    }

    fun create(customer: Customer): Customer {
        return withConnection { conn ->
            val stmt = conn.prepareStatement(
                "INSERT INTO customers (full_name, email, phone, password_hash) VALUES (?, ?, ?, ?)",
                java.sql.Statement.RETURN_GENERATED_KEYS
            )
            stmt.setString(1, customer.fullName)
            stmt.setString(2, customer.email)
            stmt.setString(3, customer.phone)
            stmt.setString(4, customer.passwordHash)
            stmt.executeUpdate()
            val rs = stmt.generatedKeys
            if (rs.next()) {
                customer.copy(customerId = rs.getInt(1))
            } else {
                customer
            }
        }
    }

    fun update(customer: Customer): Customer? {
        return withConnection { conn ->
            val stmt = conn.prepareStatement(
                "UPDATE customers SET full_name = ?, phone = ? WHERE customer_id = ?"
            )
            stmt.setString(1, customer.fullName)
            stmt.setString(2, customer.phone)
            stmt.setInt(3, customer.customerId ?: return@withConnection null)
            stmt.executeUpdate()
            customer
        }
    }

    private fun <T> withConnection(block: (Connection) -> T): T {
        return dataSource.connection.use(block)
    }

    private fun mapToCustomer(rs: ResultSet): Customer {
        return Customer(
            customerId = rs.getInt("customer_id"),
            fullName = rs.getString("full_name"),
            email = rs.getString("email"),
            phone = rs.getString("phone"),
            passwordHash = rs.getString("password_hash"),
            registrationDate = rs.getTimestamp("registration_date")?.toLocalDateTime()
        )
    }
}

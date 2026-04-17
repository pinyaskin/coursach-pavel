package shopeasy.domain

/**
 * Адрес покупателя
 */
data class Address(
    val addressId: Int? = null,
    val customerId: Int,
    val country: String? = null,
    val city: String,
    val street: String,
    val house: String,
    val apartment: String? = null,
    val postalCode: String? = null,
    val addressType: AddressType
)

enum class AddressType {
    DELIVERY,
    PAYMENT
}

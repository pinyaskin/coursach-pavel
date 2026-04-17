package shopeasy.domain

/**
 * Категория товаров
 */
data class Category(
    val categoryId: Int? = null,
    val name: String,
    val description: String? = null,
    val parentCategoryId: Int? = null
)

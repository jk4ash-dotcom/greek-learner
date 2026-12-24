package com.greekpoc.learner

import android.app.Application
import com.greekpoc.learner.data.PackRepository
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob

open class GreekApp : Application() {
    private val appScope = CoroutineScope(SupervisorJob() + Dispatchers.Main.immediate)
    private val catalog = CatalogLoader(appScope) { loadRepository() }

    val repository get() = catalog.repository
    val loadError get() = catalog.loadError

    protected open suspend fun loadRepository(): PackRepository = PackRepository.load(this)

    override fun onCreate() {
        super.onCreate()
        catalog.start()
    }

    companion object {
        fun from(context: android.content.Context): GreekApp =
            context.applicationContext as GreekApp
    }
}

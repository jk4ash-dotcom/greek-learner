package com.greekpoc.learner

import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

class OfflineSecurityManifestTest {
    private val manifestText: String
        get() {
            val candidates = listOf(
                File("src/main/AndroidManifest.xml"),
                File("app/src/main/AndroidManifest.xml")
            )
            val file = candidates.firstOrNull { it.isFile }
                ?: error("Could not locate AndroidManifest.xml")
            return file.readText()
        }

    @Test
    fun manifestDeclaresNoInternetOrNetworkPermissions() {
        val text = manifestText
        assertFalse("INTERNET permission must not be declared", text.contains("android.permission.INTERNET"))
        assertFalse("ACCESS_NETWORK_STATE must not be declared", text.contains("ACCESS_NETWORK_STATE"))
        assertFalse("ACCESS_WIFI_STATE must not be declared", text.contains("ACCESS_WIFI_STATE"))
    }

    @Test
    fun manifestHardensBackupCleartextAndStartupInitializers() {
        val text = manifestText
        assertTrue("allowBackup must be false", text.contains("android:allowBackup=\"false\""))
        assertTrue("usesCleartextTraffic must be false", text.contains("android:usesCleartextTraffic=\"false\""))
        assertTrue("EmojiCompatInitializer must be removed", text.contains("EmojiCompatInitializer"))
        assertTrue("ProfileInstallerInitializer must be removed", text.contains("ProfileInstallerInitializer"))
        assertTrue("ProfileInstallReceiver must be removed", text.contains("ProfileInstallReceiver"))
        assertTrue("tools:node=remove must be used", text.contains("tools:node=\"remove\""))
    }
}

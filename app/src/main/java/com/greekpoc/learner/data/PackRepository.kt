package com.greekpoc.learner.data

import android.content.Context
import kotlinx.coroutines.CoroutineDispatcher
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext
import kotlinx.serialization.json.Json
import java.io.ByteArrayOutputStream
import java.io.FileNotFoundException
import java.io.IOException
import java.io.InputStream
import java.io.PushbackInputStream
import java.util.zip.GZIPInputStream

class PackRepository private constructor(
    val catalog: Catalog,
    @Volatile private var glosses: Map<String, Gloss>?,
    initialBooks: Map<String, LoadedBook>,
    private val assetOpener: (String) -> InputStream,
    private val glossCandidates: List<String>,
    private val io: CoroutineDispatcher
) {
    val metaVersion: String get() = catalog.version
    val scope: String get() = catalog.scope
    val bookSummaries: List<CatalogBook> get() = catalog.books
    val glossesReady: Boolean get() = glosses != null

    @Volatile
    private var books: Map<String, LoadedBook> = initialBooks

    fun chaptersFor(book: String): List<ChapterIndex> =
        books[book]?.pack?.chapters ?: emptyList()

    fun verse(id: String): Verse? = books[id.substringBefore('.')]?.index?.byId?.get(id)

    fun gloss(id: String?): Gloss? {
        val key = id ?: return null
        return glosses?.get(key)
    }

    fun glossForToken(token: Token): Gloss? = gloss(token.glossId)

    fun lookupWordGloss(verseId: String, surface: String): Pair<Token, Gloss?>? {
        val v = verse(verseId) ?: return null
        val tok = GreekText.findToken(v, surface) ?: return null
        return tok to gloss(tok.glossId)
    }

    fun versesInChapter(book: String, chapter: Int): List<Verse> =
        books[book]?.index?.byChapter?.get(chapter) ?: emptyList()

    fun isBookLoaded(book: String): Boolean = books.containsKey(book)

    suspend fun ensureGlosses(): Map<String, Gloss> = withContext(io) {
        glosses?.let { return@withContext it }
        glossMutex.withLock {
            glosses?.let { return@withLock it }
            val text = readAssetText(assetOpener, *glossCandidates.toTypedArray())
            val loaded: Map<String, Gloss> = json.decodeFromString(text)
            glosses = loaded
            loaded
        }
    }

    suspend fun ensureBook(book: String): Pack = withContext(io) {
        books[book]?.let { return@withContext it.pack }
        bookMutex.withLock {
            books[book]?.let { return@withLock it.pack }
            val summary = catalog.books.find { it.osis == book }
                ?: error("Unknown book $book")
            val candidates = assetCandidates(summary.assetGz, summary.asset)
            val text = readAssetText(assetOpener, *candidates.toTypedArray())
            val pack = json.decodeFromString(Pack.serializer(), text)
            books = books + (book to LoadedBook(pack, BookIndex.from(pack)))
            pack
        }
    }

    private val bookMutex = Mutex()
    private val glossMutex = Mutex()

    private class LoadedBook(val pack: Pack, val index: BookIndex)

    private data class BookIndex(
        val byId: Map<String, Verse>,
        val byChapter: Map<Int, List<Verse>>
    ) {
        companion object {
            fun from(pack: Pack): BookIndex {
                val byId = HashMap<String, Verse>(pack.verses.size)
                val byChapter = HashMap<Int, MutableList<Verse>>()
                for (v in pack.verses) {
                    byId[v.id] = v
                    byChapter.getOrPut(v.chapter) { mutableListOf() }.add(v)
                }
                val ordered = HashMap<Int, List<Verse>>(byChapter.size)
                for (ch in pack.chapters) {
                    val list = ch.verseIds.mapNotNull { byId[it] }
                    if (list.isNotEmpty()) ordered[ch.chapter] = list
                }
                for ((ch, list) in byChapter) {
                    ordered.putIfAbsent(ch, list)
                }
                return BookIndex(byId, ordered)
            }
        }
    }

    companion object {
        private const val CATALOG = "data/catalog.json"
        private const val GLOSSES_GZ = "data/glosses.json.gz"
        private const val GLOSSES_PLAIN = "data/glosses.json"

        const val MAX_ASSET_BYTES = 32 * 1024 * 1024

        @Volatile
        private var instance: PackRepository? = null

        private val json = Json {
            ignoreUnknownKeys = true
            isLenient = true
        }

        fun normalizeAssetPath(path: String): String {
            val trimmed = path.trim().removePrefix("/")
            return if (trimmed.startsWith("data/")) trimmed else "data/$trimmed"
        }

        fun assetCandidates(vararg paths: String?): List<String> =
            paths.filterNotNull()
                .map { it.trim() }
                .filter { it.isNotEmpty() }
                .onEach(::requireSafeAssetPath)
                .map { normalizeAssetPath(it) }
                .distinct()

        private fun requireSafeAssetPath(path: String) {
            val unsafe = path.startsWith("/") || '\\' in path || path.split('/').any { it == ".." }
            require(!unsafe) { "Unsafe asset path in catalog: $path" }
        }

        fun readAssetText(opener: (String) -> InputStream, vararg candidates: String): String {
            require(candidates.isNotEmpty()) { "No asset candidates" }
            var last: Exception? = null
            for (path in candidates) {
                try {
                    opener(path).use { raw ->
                        return decodePossiblyGzipped(raw)
                    }
                } catch (e: AssetTooLargeException) {
                    throw AssetTooLargeException(e.maxBytes, path)
                } catch (e: FileNotFoundException) {
                    last = e
                } catch (e: IOException) {
                    last = e
                }
            }
            throw IOException("Missing asset (tried: ${candidates.joinToString()})", last)
        }

        fun decodePossiblyGzipped(raw: InputStream, maxBytes: Int = MAX_ASSET_BYTES): String {
            val pushback = PushbackInputStream(raw, 2)
            val header = ByteArray(2)
            val n = pushback.read(header)
            if (n > 0) {
                pushback.unread(header, 0, n)
            }
            val stream: InputStream =
                if (n == 2 && header[0] == 0x1f.toByte() && header[1] == 0x8b.toByte()) {
                    GZIPInputStream(pushback)
                } else {
                    pushback
                }
            return String(readCapped(stream, maxBytes), Charsets.UTF_8)
        }

        private fun readCapped(stream: InputStream, maxBytes: Int): ByteArray {
            val out = ByteArrayOutputStream()
            val buf = ByteArray(8192)
            while (true) {
                val n = stream.read(buf)
                if (n < 0) break
                if (out.size() + n > maxBytes) throw AssetTooLargeException(maxBytes)
                out.write(buf, 0, n)
            }
            return out.toByteArray()
        }

        fun fromOpener(
            opener: (String) -> InputStream,
            io: CoroutineDispatcher = Dispatchers.IO
        ): PackRepository {
            val catalogText = readAssetText(opener, CATALOG)
            val catalog = json.decodeFromString(Catalog.serializer(), catalogText)
            val glossCandidates = assetCandidates(
                catalog.glossesAssetGz,
                catalog.glossesAsset,
                GLOSSES_GZ,
                GLOSSES_PLAIN
            )
            return PackRepository(
                catalog = catalog,
                glosses = null,
                initialBooks = emptyMap(),
                assetOpener = opener,
                glossCandidates = glossCandidates,
                io = io
            )
        }

        suspend fun load(
            context: Context,
            io: CoroutineDispatcher = Dispatchers.IO
        ): PackRepository {
            instance?.let { return it }
            return withContext(io) {
                instance ?: synchronized(this@Companion) {
                    instance ?: fromOpener(context.applicationContext.assets::open, io).also {
                        instance = it
                    }
                }
            }
        }
    }
}

class AssetTooLargeException(val maxBytes: Int, path: String? = null) :
    IOException(
        if (path != null) "Asset $path exceeds max size ($maxBytes bytes)"
        else "Asset exceeds max size ($maxBytes bytes)"
    )

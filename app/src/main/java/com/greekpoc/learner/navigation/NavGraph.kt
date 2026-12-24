package com.greekpoc.learner.navigation

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import androidx.navigation.navArgument
import com.greekpoc.learner.GreekApp
import com.greekpoc.learner.data.PackRepository
import com.greekpoc.learner.runCatchingCancellable
import com.greekpoc.learner.ui.LoadUiCopy
import com.greekpoc.learner.ui.LoadUiState
import com.greekpoc.learner.ui.screens.AboutScreen
import com.greekpoc.learner.ui.screens.BookScreen
import com.greekpoc.learner.ui.screens.ChapterScreen
import com.greekpoc.learner.ui.screens.HomeScreen
import com.greekpoc.learner.ui.screens.VerseScreen

@Composable
fun GreekNavGraph() {
    val app = GreekApp.from(LocalContext.current)
    val repo by app.repository.collectAsStateWithLifecycle()
    val loadError by app.loadError.collectAsStateWithLifecycle()

    when (val state = LoadUiState.from(repo, loadError)) {
        LoadUiState.Loading -> LoadingPane(LoadUiCopy.CATALOG_LOADING)
        is LoadUiState.Error -> ErrorPane(state.title, state.detail)
        is LoadUiState.Ready -> ReadyNavHost(state.repo)
    }
}

@Composable
private fun ReadyNavHost(repo: PackRepository) {
    val navController = rememberNavController()
    NavHost(navController = navController, startDestination = Routes.HOME) {
        composable(Routes.HOME) {
            HomeScreen(
                repo = repo,
                onSelectBook = { navController.navigate(Routes.book(it)) },
                onOpenAbout = { navController.navigate(Routes.ABOUT) }
            )
        }
        composable(Routes.ABOUT) {
            AboutScreen(
                repo = repo,
                onBack = { navController.popBackStack() }
            )
        }
        composable(
            route = Routes.BOOK,
            arguments = listOf(navArgument("book") { type = NavType.StringType })
        ) { backStack ->
            val book = backStack.arguments?.getString("book") ?: return@composable
            BookLoaderGate(repo = repo, book = book) {
                BookScreen(
                    repo = repo,
                    book = book,
                    onSelectChapter = { navController.navigate(Routes.chapter(book, it)) },
                    onBack = { navController.popBackStack() }
                )
            }
        }
        composable(
            route = Routes.CHAPTER,
            arguments = listOf(
                navArgument("book") { type = NavType.StringType },
                navArgument("chapter") { type = NavType.IntType }
            )
        ) { backStack ->
            val book = backStack.arguments?.getString("book") ?: return@composable
            val chapter = backStack.arguments?.getInt("chapter") ?: return@composable
            BookLoaderGate(repo = repo, book = book) {
                ChapterScreen(
                    repo = repo,
                    book = book,
                    chapter = chapter,
                    onSelectVerse = { navController.navigate(Routes.verse(it)) },
                    onBack = { navController.popBackStack() }
                )
            }
        }
        composable(
            route = Routes.VERSE,
            arguments = listOf(navArgument("verseId") { type = NavType.StringType })
        ) { backStack ->
            val verseId = backStack.arguments?.getString("verseId") ?: return@composable
            val book = verseId.substringBefore('.')
            BookLoaderGate(repo = repo, book = book) {
                VerseScreen(
                    repo = repo,
                    verseId = verseId,
                    onSelectVerse = { target ->
                        navController.navigate(Routes.verse(target)) {
                            popUpTo(Routes.VERSE) { inclusive = true }
                        }
                    },
                    onBack = { navController.popBackStack() }
                )
            }
        }
    }
}

@Composable
private fun BookLoaderGate(
    repo: PackRepository,
    book: String,
    content: @Composable () -> Unit
) {
    var loaded by remember(book) { mutableStateOf(repo.isBookLoaded(book) && repo.glossesReady) }
    var error by remember(book) { mutableStateOf<String?>(null) }

    LaunchedEffect(book) {
        if (!loaded) {
            runCatchingCancellable {
                repo.ensureBook(book)
                repo.ensureGlosses()
            }.onSuccess {
                loaded = true
            }.onFailure {
                error = LoadUiCopy.errorDetail(it)
            }
        }
    }

    when {
        error != null -> ErrorPane(LoadUiCopy.CATALOG_ERROR_TITLE, error ?: LoadUiCopy.DEFAULT_ERROR_DETAIL)
        !loaded -> LoadingPane("Loading $book…")
        else -> content()
    }
}

@Composable
private fun LoadingPane(label: String) {
    Column(
        modifier = Modifier.fillMaxSize().padding(24.dp),
        verticalArrangement = Arrangement.Center,
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        CircularProgressIndicator()
        Text(
            text = label,
            style = MaterialTheme.typography.bodyMedium,
            modifier = Modifier.padding(top = 12.dp)
        )
    }
}

@Composable
private fun ErrorPane(title: String, detail: String) {
    Column(
        modifier = Modifier.fillMaxSize().padding(24.dp),
        verticalArrangement = Arrangement.Center,
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        Text(text = title, style = MaterialTheme.typography.titleMedium)
        Text(
            text = detail,
            style = MaterialTheme.typography.bodyMedium,
            modifier = Modifier.padding(top = 8.dp)
        )
    }
}

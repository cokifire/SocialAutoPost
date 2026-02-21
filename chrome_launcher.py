import pathlib
import typing
from playwright.async_api import async_playwright, BrowserContext
from typing import Optional


class ChromeProfileLauncher:
    def __init__(
        self,
        user_data_dir: str,
        chrome_path: str,
        headless: bool = False,
    ):
        self.user_data_dir = user_data_dir
        self.chrome_path = chrome_path
        self.headless = headless

    async def launch(
        self,
        init_script: Optional[typing.Union[str, pathlib.Path]] = None,
        ) -> BrowserContext:
        """
        启动一个使用真实 Chrome + 持久 profile 的 BrowserContext
        """
        playwright = await async_playwright().start()

        # keep a reference so we can stop Playwright later and avoid
        # unclosed transport warnings on program exit
        self._playwright = playwright

        try:
            context = await playwright.chromium.launch_persistent_context(
                user_data_dir=self.user_data_dir,
                headless=self.headless,
                executable_path=self.chrome_path,
                args=[
                    "--no-first-run",
                    "--no-default-browser-check",
                    "--disable-infobars",
                    "--disable-dev-shm-usage",
                    "--disable-background-networking",
                    "--disable-background-timer-throttling",
                    "--disable-renderer-backgrounding",
                    "--disable-backgrounding-occluded-windows",
                    "--disable-component-update",
                    "--disable-domain-reliability",
                    "--disable-client-side-phishing-detection",
                    "--disable-hang-monitor",
                    "--disable-popup-blocking",
                    "--disable-prompt-on-repost",
                    "--disable-sync",
                    "--password-store=basic",
                    "--use-mock-keychain",
                ],
            )
        except Exception as exc:
            # Clean up playwright instance before raising
            try:
                await playwright.stop()
            except Exception:
                pass
            # Friendly message with steps to free the profile directory on Windows
            msg = (
                f"Failed to open persistent Chrome profile '{self.user_data_dir}': {exc}\n"
                "This usually means the profile directory is in use by another Chrome instance.\n"
                "To fix: close all Chrome windows that may be using this profile. On Windows you can run:\n"
                "  Task Manager -> End Task for all 'chrome.exe' processes, or run in an elevated PowerShell:\n"
                "  Stop-Process -Name chrome -Force\n"
                "Or from cmd:\n"
                "  taskkill /F /IM chrome.exe\n"
                "If you need to keep other Chrome instances running, specify a different `user_data_dir` for this launcher,\n"
                "or run with an ephemeral browser context instead."
            )
            raise RuntimeError(msg) from exc

        if init_script:
            # 如果是 Path 对象,使用 path 参数
            if isinstance(init_script, pathlib.Path):
                await context.add_init_script(path=init_script)
            else:
                await context.add_init_script(script=init_script)

        return context

    async def close(self) -> None:
        """Stop the underlying Playwright instance to close transports."""
        if hasattr(self, "_playwright") and self._playwright is not None:
            try:
                await self._playwright.stop()
            except Exception:
                pass

    async def __aenter__(self):
        """Async context manager entry."""
        self._context = await self.launch()
        return self._context

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit - closes context and stops Playwright."""
        try:
            if hasattr(self, "_context") and self._context is not None:
                await self._context.close()
        except Exception:
            pass
        await self.close()
        return False
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import subprocess


def pdf_export_available():

    return bool(
        shutil.which("libreoffice")
        or shutil.which("soffice")
    )


def convert_docx_to_pdf(document_bytes):

    executable = (
        shutil.which("libreoffice")
        or shutil.which("soffice")
    )

    if not executable:

        raise RuntimeError(
            "PDF export requires LibreOffice."
        )

    with TemporaryDirectory() as directory:

        root = Path(directory)

        source = root / "document.docx"
        target = root / "document.pdf"
        profile = root / "lo_profile"

        source.write_bytes(document_bytes)

        result = subprocess.run(
            [
                executable,
                f"-env:UserInstallation={profile.as_uri()}",
                "--headless",
                "--convert-to",
                "pdf",
                "--outdir",
                str(root),
                str(source)
            ],
            capture_output=True,
            text=True,
            timeout=90
        )

        if result.returncode != 0 or not target.exists():

            raise RuntimeError(
                "PDF conversion failed: "
                + result.stderr[:500]
            )

        return target.read_bytes()

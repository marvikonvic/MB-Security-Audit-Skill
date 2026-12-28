# Third-party notices

Cloudflare Security Audit Skill informed the review methodology. Preserve the [original MIT notice](licenses/Cloudflare-MIT.txt) alongside [LICENSE](LICENSE). See the [upstream revision](https://github.com/cloudflare/security-audit-skill/blob/ff8913ca900023b4b50b7d0db54fb9c321d7d29f/LICENSE).

The source ZIP contains dependency specifications. Wheels, browsers, Node modules and the Python runtime are installed separately. The release CycloneDX inventory lists pinned packages. Consult the installed distributions for complete terms, including transitive components. Redistributing binaries may require additional notices.

- [Qt for Python](https://doc.qt.io/qtforpython-6/licenses.html) includes PySide6 Essentials and Shiboken6. Check the applicable Qt module and commercial or open-source terms before redistribution.
- [Python dependencies](requirements.txt) include jsonschema, PyYAML, python-docx, lxml, pypdf, openpyxl and XlsxWriter. Each retains its own license.
- [Browser tests](ci/browser/package-lock.json) use Playwright Core and axe-core under their respective upstream terms.
- [Standards and guidance](references/compliance.md) and [methodology sources](references/sources.md) remain the property of their respective authors. Local mapping does not imply endorsement or a right to redistribute standards.

import logging
import markdown
from pathlib import Path
from jinja2 import Environment, FileSystemLoader
from xhtml2pdf import pisa

logger = logging.getLogger(__name__)

class Exporter:
    def __init__(self, template_dir: str = "templates"):
        self.template_dir = Path(template_dir)
        self.env = Environment(loader=FileSystemLoader(str(self.template_dir)))

    def convert_md_to_pdf(self, md_content: str, output_path: str, css_file: str = "style.css"):
        """
        Converts raw markdown content to PDF using xhtml2pdf and Jinja2.
        """
        # Convert MD to HTML
        html_body = markdown.markdown(md_content, extensions=['extra', 'smarty'])
        
        # Load Template
        template = self.env.get_template("template.html")
        
        # We need to inline the CSS or provide it significantly for xhtml2pdf
        # xhtml2pdf handles external links usually if path is correct.
        
        full_html = template.render(content=html_body)

        logger.info(f"Generating PDF to {output_path}...")
        
        output_file = Path(output_path)
        
        # For xhtml2pdf, we usually need to ensure the CSS path is resolved or read content.
        # But let's try passing the context path.
        # Ideally, we inject the CSS content into the HTML for maximum reliability.
        css_path = self.template_dir / css_file
        css_content = ""
        if css_path.exists():
            with open(css_path, "r", encoding="utf-8") as f:
                css_content = f.read()

        # Inject CSS into Template (assuming template has a slot or we just append to head)
        # My template had <link>, but injecting is safer for pisa.
        # Let's just rely on the link if we set base_url correctly, or modify html.
        
        # Simpler: Make sure base_url is set to template_dir
        with open(output_file, "wb") as result_file:
            # link_callback could be used to resolve paths
            pisa_status = pisa.CreatePDF(
                src=full_html,
                dest=result_file,
                path=str(self.template_dir) + "/" # Base path for relative links
            )
        
        if pisa_status.err:
            raise RuntimeError(f"PDF generation error: {pisa_status.err}")
        
        return output_path

def generate_pdf_from_md(md_file: Path, output_file: Path):
    if not md_file.exists():
        raise FileNotFoundError(f"Markdown file not found: {md_file}")
    
    with open(md_file, "r", encoding="utf-8") as f:
        md_content = f.read()

    base_dir = Path(__file__).parent.parent
    templates_dir = base_dir / "templates"
    
    exporter = Exporter(template_dir=str(templates_dir))
    exporter.convert_md_to_pdf(md_content, str(output_file))

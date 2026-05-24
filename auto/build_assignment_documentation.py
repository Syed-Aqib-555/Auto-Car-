from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


OUTPUT_DIR = Path("Documentation")
OUTPUT_PATH = OUTPUT_DIR / "AutoCarePlus_Assignment4_Documentation.docx"


BLUE = "2E74B5"
DARK_BLUE = "1F4D78"
INK = "172033"
MUTED = "516070"
LIGHT_BLUE = "E8EEF5"
LIGHT_GRAY = "F2F4F7"
BORDER = "D6E1EA"


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_border(cell, color=BORDER, size="8"):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)

    for edge in ("top", "left", "bottom", "right"):
        tag = "w:{}".format(edge)
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), size)
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), color)


def set_cell_margins(cell, top=100, start=140, bottom=100, end=140):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)

    for margin_name, value in {
        "top": top,
        "start": start,
        "bottom": bottom,
        "end": end,
    }.items():
        tag = "w:{}".format(margin_name)
        element = tc_mar.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            tc_mar.append(element)
        element.set(qn("w:w"), str(value))
        element.set(qn("w:type"), "dxa")


def set_table_width(table, width_dxa=9360):
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(width_dxa))
    tbl_w.set(qn("w:type"), "dxa")
    table.alignment = WD_TABLE_ALIGNMENT.LEFT


def style_run(run, bold=False, italic=False, size=11, color=INK):
    run.bold = bold
    run.italic = italic
    run.font.name = "Calibri"
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor.from_string(color)


def add_heading(doc, text, level=1):
    paragraph = doc.add_heading(text, level=level)
    for run in paragraph.runs:
        run.font.name = "Calibri"
        run.font.color.rgb = RGBColor.from_string(BLUE if level < 3 else DARK_BLUE)
        run.bold = True
        if level == 1:
            run.font.size = Pt(16)
        elif level == 2:
            run.font.size = Pt(13)
        else:
            run.font.size = Pt(12)
    paragraph.paragraph_format.space_before = Pt(12 if level == 1 else 8)
    paragraph.paragraph_format.space_after = Pt(6 if level == 1 else 4)
    return paragraph


def add_body(doc, text):
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_after = Pt(6)
    paragraph.paragraph_format.line_spacing = 1.1
    run = paragraph.add_run(text)
    style_run(run)
    return paragraph


def add_bullet(doc, text):
    paragraph = doc.add_paragraph(style="List Bullet")
    paragraph.paragraph_format.space_after = Pt(4)
    paragraph.paragraph_format.left_indent = Inches(0.5)
    paragraph.paragraph_format.first_line_indent = Inches(-0.25)
    run = paragraph.add_run(text)
    style_run(run)
    return paragraph


def add_numbered(doc, text):
    paragraph = doc.add_paragraph(style="List Number")
    paragraph.paragraph_format.space_after = Pt(4)
    paragraph.paragraph_format.left_indent = Inches(0.5)
    paragraph.paragraph_format.first_line_indent = Inches(-0.25)
    run = paragraph.add_run(text)
    style_run(run)
    return paragraph


def add_code_block(doc, text):
    table = doc.add_table(rows=1, cols=1)
    set_table_width(table)
    cell = table.cell(0, 0)
    set_cell_shading(cell, "F7FAFC")
    set_cell_border(cell, "CBD5E1", "6")
    set_cell_margins(cell, top=120, start=160, bottom=120, end=160)
    paragraph = cell.paragraphs[0]
    paragraph.paragraph_format.space_after = Pt(0)
    run = paragraph.add_run(text)
    run.font.name = "Consolas"
    run.font.size = Pt(9.5)
    run.font.color.rgb = RGBColor.from_string("263241")
    doc.add_paragraph()


def add_info_table(doc, rows):
    table = doc.add_table(rows=1, cols=2)
    set_table_width(table)
    table.columns[0].width = Inches(1.8)
    table.columns[1].width = Inches(4.7)

    header = table.rows[0]
    header.cells[0].text = "Item"
    header.cells[1].text = "Details"
    for cell in header.cells:
        set_cell_shading(cell, LIGHT_BLUE)
        set_cell_border(cell)
        set_cell_margins(cell)
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                style_run(run, bold=True, color=DARK_BLUE)

    for label, detail in rows:
        row = table.add_row()
        row.cells[0].text = label
        row.cells[1].text = detail
        for idx, cell in enumerate(row.cells):
            set_cell_border(cell)
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_after = Pt(0)
                for run in paragraph.runs:
                    style_run(run, bold=(idx == 0), color=DARK_BLUE if idx == 0 else INK)
    doc.add_paragraph()


def add_screenshot_placeholder(doc, number, title, instruction):
    table = doc.add_table(rows=2, cols=1)
    set_table_width(table)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    title_cell = table.cell(0, 0)
    title_cell.text = f"Screenshot {number}: {title}"
    set_cell_shading(title_cell, LIGHT_BLUE)
    set_cell_border(title_cell)
    set_cell_margins(title_cell, top=120, start=160, bottom=120, end=160)
    for paragraph in title_cell.paragraphs:
        paragraph.paragraph_format.space_after = Pt(0)
        for run in paragraph.runs:
            style_run(run, bold=True, color=DARK_BLUE)

    box_cell = table.cell(1, 0)
    set_cell_shading(box_cell, "FFFFFF")
    set_cell_border(box_cell, "9FB3C8", "12")
    set_cell_margins(box_cell, top=650, start=180, bottom=650, end=180)
    paragraph = box_cell.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_after = Pt(0)
    run = paragraph.add_run("Paste screenshot here")
    style_run(run, bold=True, size=14, color=MUTED)
    note = box_cell.add_paragraph()
    note.alignment = WD_ALIGN_PARAGRAPH.CENTER
    note.paragraph_format.space_after = Pt(0)
    note_run = note.add_run(instruction)
    style_run(note_run, italic=True, size=10, color=MUTED)
    doc.add_paragraph()


def configure_document(doc):
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.font.color.rgb = RGBColor.from_string(INK)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.1

    for style_name, size, color in [
        ("Heading 1", 16, BLUE),
        ("Heading 2", 13, BLUE),
        ("Heading 3", 12, DARK_BLUE),
    ]:
        style = doc.styles[style_name]
        style.font.name = "Calibri"
        style.font.bold = True
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor.from_string(color)

    header = section.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = header.add_run("AutoCare+ Assignment 4 Documentation")
    style_run(run, size=9, color=MUTED)

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer_run = footer.add_run("Visual Programming | Blazor Server with ADO.NET")
    style_run(footer_run, size=9, color=MUTED)


def build_document():
    OUTPUT_DIR.mkdir(exist_ok=True)
    doc = Document()
    configure_document(doc)

    title = doc.add_paragraph()
    title.paragraph_format.space_after = Pt(3)
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = title.add_run("AutoCare+ Service Bookings")
    style_run(run, bold=True, size=24, color=INK)

    subtitle = doc.add_paragraph()
    subtitle.paragraph_format.space_after = Pt(12)
    run = subtitle.add_run("Assignment 4 Documentation")
    style_run(run, size=14, color=MUTED)

    add_info_table(
        doc,
        [
            ("Subject", "Visual Programming"),
            ("Assignment", "Assignment No. 4 (CLO-3)"),
            ("Project Type", "Blazor Server web application"),
            ("Database Access", "ADO.NET with Microsoft.Data.SqlClient"),
            ("Database", "SQL Server LocalDB, AutoCarePlusDb"),
            ("Submitted By", "[Write your name here]"),
            ("Registration No.", "[Write your registration number here]"),
            ("Instructor", "Abdur Rehman Riaz"),
        ],
    )

    add_heading(doc, "1. Project Overview", 1)
    add_body(
        doc,
        "AutoCare+ is a vehicle maintenance company that needs a simple front desk system for managing service appointments. "
        "This project implements a Blazor Server application where staff can register new bookings, update existing bookings, "
        "search bookings by ID, view the full service schedule, and remove bookings when required.",
    )
    add_body(
        doc,
        "The solution follows the assignment requirement of using ADO.NET for database operations. All database queries use "
        "SqlConnection and SqlCommand, with SqlDataAdapter and DataSet used for listing bookings. Query values are passed "
        "through parameters to improve security and avoid SQL injection.",
    )

    add_heading(doc, "2. Assignment Objectives", 1)
    for item in [
        "Create a C# model class representing a single vehicle service booking.",
        "Implement Create, Read, Update, and Delete operations using ADO.NET.",
        "Use parameterized SQL commands for secure database access.",
        "Build an intuitive Blazor booking form with EditForm and validation.",
        "Display all service bookings in a clean dashboard layout.",
        "Create a reusable ServiceCard component that notifies the parent page through EventCallback.",
    ]:
        add_bullet(doc, item)

    add_heading(doc, "3. Tools and Technologies", 1)
    add_info_table(
        doc,
        [
            ("Frontend", "Blazor Server / Razor Components"),
            ("Backend Language", "C#"),
            ("Database Library", "ADO.NET using Microsoft.Data.SqlClient"),
            ("Database Server", "SQL Server LocalDB"),
            ("IDE", "Visual Studio 2026"),
            ("Styling", "Bootstrap and custom CSS"),
            ("Validation", "DataAnnotations with Blazor EditForm"),
        ],
    )

    add_heading(doc, "4. Database Design", 1)
    add_body(
        doc,
        "The database used in this project is AutoCarePlusDb. It contains a ServiceBookings table that stores the complete "
        "appointment information required by the assignment.",
    )
    add_info_table(
        doc,
        [
            ("BookingId", "int, primary key, identity/auto-increment"),
            ("CustomerName", "nvarchar(100), required"),
            ("VehicleNumber", "nvarchar(30), required"),
            ("ServiceType", "nvarchar(60), required"),
            ("AppointmentDate", "datetime2, required"),
        ],
    )
    add_code_block(
        doc,
        "CREATE TABLE dbo.ServiceBookings\n"
        "(\n"
        "    BookingId int IDENTITY(1,1) NOT NULL PRIMARY KEY,\n"
        "    CustomerName nvarchar(100) NOT NULL,\n"
        "    VehicleNumber nvarchar(30) NOT NULL,\n"
        "    ServiceType nvarchar(60) NOT NULL,\n"
        "    AppointmentDate datetime2 NOT NULL\n"
        ");",
    )

    add_heading(doc, "5. Application Architecture", 1)
    add_body(
        doc,
        "The project is organized into separate folders so that the code is easy to understand and maintain. The model stores "
        "booking data, the service repository handles database operations, and Razor components handle the user interface.",
    )
    add_info_table(
        doc,
        [
            ("Models/ServiceBooking.cs", "Defines the booking properties and validation rules."),
            ("Services/ServiceBookingRepository.cs", "Contains ADO.NET CRUD operations."),
            ("Services/DatabaseInitializer.cs", "Creates the database, table, and sample data automatically."),
            ("Components/Pages/Home.razor", "Main dashboard with form, lookup, and booking list."),
            ("Components/ServiceCard.razor", "Reusable component for displaying one booking."),
            ("wwwroot/app.css", "Custom dashboard styling."),
        ],
    )

    add_heading(doc, "6. Backend Implementation", 1)
    add_body(
        doc,
        "The backend logic is implemented in ServiceBookingRepository. It opens SQL connections responsibly with using/await using "
        "statements, executes parameterized commands, and returns strongly typed ServiceBooking objects to the Blazor page.",
    )
    for item in [
        "GetAllAsync uses SqlDataAdapter and DataSet to retrieve all booking records.",
        "GetByIdAsync uses SqlCommand and SqlDataReader to find one booking by ID.",
        "CreateAsync inserts a new booking and returns the generated BookingId.",
        "UpdateAsync modifies the selected booking based on BookingId.",
        "DeleteAsync removes a booking by BookingId.",
    ]:
        add_bullet(doc, item)
    add_code_block(
        doc,
        "command.Parameters.Add(\"@BookingId\", SqlDbType.Int).Value = bookingId;\n"
        "command.Parameters.Add(\"@CustomerName\", SqlDbType.NVarChar, 100).Value = booking.CustomerName.Trim();\n"
        "command.Parameters.Add(\"@VehicleNumber\", SqlDbType.NVarChar, 30).Value = booking.VehicleNumber.Trim().ToUpperInvariant();",
    )

    add_heading(doc, "7. Frontend Implementation", 1)
    add_body(
        doc,
        "The frontend is designed for a front desk staff member who may not be highly technical. The main page contains a clear "
        "booking form, dashboard summary tiles, a quick lookup area, and service cards for all scheduled appointments.",
    )
    for item in [
        "The booking form is built with EditForm and bound to a ServiceBooking object.",
        "InputText, InputSelect, and datetime-local controls are used for booking data entry.",
        "DataAnnotationsValidator and ValidationSummary display validation errors.",
        "The page loops through all bookings and renders a ServiceCard for each booking.",
        "Edit and Delete actions are handled by the parent page after receiving EventCallback notifications from ServiceCard.",
    ]:
        add_bullet(doc, item)

    add_heading(doc, "8. Reusable ServiceCard Component", 1)
    add_body(
        doc,
        "The ServiceCard component encapsulates the display of a single booking. It receives a ServiceBooking object as a parameter "
        "and exposes OnEdit and OnDelete callbacks. This makes the component reusable and keeps business logic in the parent page.",
    )
    add_code_block(
        doc,
        "<ServiceCard Booking=\"@booking\" OnEdit=\"@StartEdit\" OnDelete=\"@DeleteBookingAsync\" />",
    )

    add_heading(doc, "9. Screenshot Placeholders", 1)
    add_body(
        doc,
        "Paste your screenshots into the placeholders below. Recommended screenshots are listed in the same order as a normal "
        "assignment demonstration.",
    )
    placeholders = [
        ("Visual Studio Solution Explorer", "Paste the screenshot showing Models, Services, Components, DatabaseScripts, and Program.cs."),
        ("Application Home Dashboard", "Paste the full dashboard showing the AutoCare+ title, summary tiles, form, and schedule section."),
        ("Booking Form Filled", "Paste the screenshot after entering customer name, vehicle number, service type, and appointment date."),
        ("Booking Saved in Service Schedule", "Paste the screenshot showing the newly added booking card in the list."),
        ("Edit Booking Mode", "Paste the screenshot showing an existing booking loaded back into the form for editing."),
        ("Updated Booking Result", "Paste the screenshot showing the updated service booking after saving changes."),
        ("Delete Booking Action", "Paste the screenshot after deleting a booking or showing the success message."),
        ("Database Table in SQL Server", "Paste the screenshot of the ServiceBookings table records in SQL Server or SSMS."),
        ("Build Output", "Paste the screenshot showing Build succeeded with zero errors."),
    ]
    for index, (title, instruction) in enumerate(placeholders, start=1):
        add_screenshot_placeholder(doc, index, title, instruction)

    add_heading(doc, "10. Testing and Verification", 1)
    for item in [
        "The project builds successfully without compilation errors.",
        "The application starts in the browser using the Visual Studio run button.",
        "The database is created automatically if it does not already exist.",
        "A new booking can be inserted from the form.",
        "Existing bookings can be displayed as service cards.",
        "A booking can be searched by ID and loaded for editing.",
        "Updated booking information is saved to SQL Server.",
        "A booking can be deleted from the schedule.",
    ]:
        add_numbered(doc, item)

    add_heading(doc, "11. Conclusion", 1)
    add_body(
        doc,
        "The AutoCare+ Service Bookings application satisfies the assignment requirements by combining a Blazor Server interface "
        "with secure ADO.NET database operations. It provides a practical service booking dashboard for front desk staff and "
        "keeps the code organized through model, service, and component separation.",
    )

    doc.save(OUTPUT_PATH)
    print(OUTPUT_PATH.resolve())


if __name__ == "__main__":
    build_document()

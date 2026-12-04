# Student Module

Owner: Member 1
Jira Epic: Student Module

## User Stories

### IOP-7: Student Registration
As a student, I want to create a new account by providing my full name, email, password, university, and academic information, so that I can access the platform and apply for available internship opportunities.

**Acceptance Criteria**
- Account is created when all required fields are valid.
- An error is shown if the email is already registered.
- The form cannot be submitted with empty required fields.

### IOP-8: Student Login
As a registered student, I want to log in using my email and password, so that I can securely access my account, browse available internship opportunities, and manage my applications.

**Acceptance Criteria**
- A correct email and password take the student to the opportunities page.
- A wrong email or password shows "Invalid email or password".
- Student pages cannot be accessed without logging in.

### IOP-9: Browse Internship Opportunities
As a student, I want to browse available internship opportunities and view their details, including company name, internship description, requirements, location, and duration, so that I can find suitable internship opportunities.

**Acceptance Criteria**
- Only open opportunities are listed; expired ones are hidden.
- Each opportunity shows company name, description, requirements, location and duration.
- If there are no opportunities, "No opportunities available" is shown.

### IOP-10: Apply for Internship
As a student, I want to apply for an internship opportunity by submitting my application and uploading my CV, so that the company can review my qualifications and consider me for the internship.

**Acceptance Criteria**
- The application is saved with status "Pending" after submitting with a CV.
- The application cannot be submitted without a CV.
- Only PDF files are accepted, with a maximum size of 5 MB.
- A student cannot apply twice to the same opportunity, or after the deadline.
- A confirmation message is shown after applying.

### IOP-11: Track Application Status
As a student, I want to track the status of my internship applications, such as Pending, Accepted, or Rejected, so that I can stay informed about the progress of my applications.

**Acceptance Criteria**
- The student sees a list of all their applications with opportunity title, company and date.
- Each application shows its current status: Pending, Accepted or Rejected.
- The student sees only their own applications.

## Open Questions
1. Is a university email required, or can any email be used?
2. Can a student apply to more than one opportunity at the same time?
3. Can a student withdraw an application after submitting it?

## Risks
- No real student data may be used. Testing will use fake accounts only (e.g. Test Student 1, Test Student 2).

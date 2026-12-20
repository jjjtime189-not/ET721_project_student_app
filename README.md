# ET721_project_student_app
ET721_project_student_app

CREATED BY JOSEPH ALI-SHAW

flask_auth: table blog, blog_comments, blog_likes, users
image_app: images
todo_db: tasks

-ET721_project_student_app
    static
        uploads
            any uploaded images
        imguploader_script.js
        imguploader_style.css
        script.js
        style.css
        styleBlog.css
        todo_script.js
        todo_style.css
    templates
        base.html
        baseBlog.html
        blogs.html
        dashboard.html
        imageuploader.html
        indexBlog.html
        login.html
        signup.html
        todo_list.html
    app.py
    README.md
    requirements.txt

This app was made to increase productivity of students utilizing it by allowing for the utilization of multiple useful features. This includes a checklist, blog, and image uploading which can be used as desired. You must have and use an account for this app. 

app.py: This file is the backend for all the files and contains all functional code.

1. User Login System
Students must be able to securely log in to the Learning Management App.
Authentication should allow access to personal features such as tasks, blogs, and uploaded notes.
base.html and login.html: these files make up the login page frontend used to log into the application. Links to dashboard.html and signup.html
signup.html: this file makes up the signup page frontend use. Links back to base.html and login.html
script.js: This file verifies that the password entered for the sign up page is long enough for security purposes.
style.css: This file contains the cosmetic details applied to the login, signup, and dashboard pages.
dashboard.html: This file is the webpage that links to all other features within the project. Links to login.html and base.html, todo_list.html, baseBlog.html and baseIndex.html, and imageuploader.html
flask_auth database holds the table users which holds details on the users.

2. To-Do List Feature
Users can create, update, and delete tasks.
Tasks can be categorized (e.g., academic, personal, deadlines).
Tasks can be marked as completed for progress tracking.
todo_list.html: This file is the webpage used to access, view, and make changes to your to-do list. Link to dashboard.html
todo_script.js: This file handles changes made to the to-do list as well as loading in the to-do list.
todo_style.css: This file contains the cosmetic details applied to the todo_list page.'
todo_db holds the table tasks which holds the added tasks

3. Blog Section
Students can write and publish blog posts about learning experiences, study tips, or projects.
Readers can comment on posts and use a like feature to provide engagement and feedback.
baseBlog.html, indexBlog.html, blogs.html: This file is the webpage used to access, view, and make changes to your to-do list. Link to dashboard.html
styleBlog.css: This file contains the cosmetic details applied to the Blog pages.
flask_auth database holds the tables blog, blog_comments, and blog_likes, which holds the blogs, the comments on the blogs, and the likes stored.

4. Image Upload for Notes
Users can upload images of handwritten or digital notes.
The system should provide image preview and download functionality.
imageuploader.html: This file is the webpage used to access, view, and make changes to your images. Link to dashboard.html
imageuploader_script.js: This file handles changes made to the to-do list as well as loading in the imageuploader list.
imageuploader_style.css: This file contains the cosmetic details applied to the imageuploader page.
the image_app database holds the images table which stores the images.

Setup
install flask, mysql, flask_sqlalchemy, werkzeug, functools, and os
install python
to run, enter command 'python app.py'
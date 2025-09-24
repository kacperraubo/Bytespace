def get_error_message_from(form):
    error_message = form.errors.as_text().split("*")[-1]
    return error_message

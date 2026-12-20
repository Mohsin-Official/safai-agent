from app.api.core.supabase import supabase


def create_report(report_data: dict):

    response = (
        supabase
        .table("Report")
        .insert(report_data)
        .execute()
    )

    return response.data
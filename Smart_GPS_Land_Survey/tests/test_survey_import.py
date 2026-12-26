from modules.survey_service import import_completed_survey


try:

    print("\n================================")
    print(" AGRICULTURAL SURVEY IMPORT")
    print("================================")

    result = import_completed_survey()

    print("\nSURVEY IMPORT SUCCESSFUL")

    print("Survey ID:", result["survey_id"])

    print("Total GPS Points:", len(result["points"]))

    print("\nAREA RESULTS")

    for key, value in result["results"].items():
        print(f"{key}: {value}")

    print("\nESP32 Acknowledged:", result["acknowledged"])

    print("\nSURVEY SAVED SUCCESSFULLY")

except Exception as error:

    print("\nSURVEY IMPORT NOT COMPLETED")
    print("Reason:", error)
    
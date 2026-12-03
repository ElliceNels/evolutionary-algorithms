from set_runner import SetRunner


def main():
    sr = SetRunner()

    sr.run_all_sets(
        save_report=True,
        run_name="final_run_fixed",
    )


if __name__ == "__main__":
    main()
items = "".join(
                f"<li>{s}</li>" for s in fails
            )

            st.markdown(
                f'<div class="card" style="--c:{color}">'
                f'<div>{adm}</div>'
                f'<div class="big">{row.status}</div>'
                f'<div>Failed subjects: <b>{len(fails)}</b></div>'
                f'<ul>{items}</ul></div>',
                unsafe_allow_html=True
            )

            if roast:

                st.subheader(
                    random.Random(adm).choice(MSG[row.status])
                )

            image_path = BASE / "assets" / f"{row.status.lower()}.svg"

            if image_path.is_file():
                st.image(str(image_path))


# ADMIN SECTION
with st.expander("Admin: update result data"):

    secret = os.environ.get("ADMIN_PASSWORD", "")

    if not secret:

        st.caption(
            "Disabled. Set the ADMIN_PASSWORD environment variable to enable it."
        )

    elif st.text_input("Password", type="password") == secret:

        new = st.data_editor(
            df,
            num_rows="dynamic",
            hide_index=True
        )

        if st.button("Save changes"):

            new = new.fillna("")

            err = validate(new)

            if err:

                st.error(err)

            else:

                new.to_csv(CSV, index=False)

                st.success(
                    "Saved. Refresh the page to see it."
                )


# FOOTER
st.caption(
    "Unofficial. Built from photos of the result sheets. "
    "Confirm with the college."
)

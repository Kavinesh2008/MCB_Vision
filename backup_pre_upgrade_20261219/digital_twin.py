import streamlit as st


def show_digital_twin(
    rating,
    mcb_type,
    voltage,
    test_current,
    scenario,
    test_active=False
):

    st.subheader("🏭 Virtual MCB Test Station")

    st.caption(
        "Software digital twin representing the proposed "
        "high-current automated MCB test machine."
    )

    # ======================================================
    # SYSTEM STATUS
    # ======================================================

    if test_active:

        system_status = "TEST RUNNING"

    else:

        system_status = "SYSTEM READY"


    status_col1, status_col2, status_col3 = st.columns(3)


    with status_col1:

        st.metric(
            "System Status",
            system_status
        )


    with status_col2:

        st.metric(
            "Test Voltage",
            f"{voltage} V"
        )


    with status_col3:

        st.metric(
            "Test Current",
            f"{test_current:.2f} A"
        )


    st.divider()


    # ======================================================
    # MAIN MACHINE
    # ======================================================

    col1, col2, col3, col4, col5 = st.columns(5)


    # ------------------------------------------------------
    # TRANSFORMER
    # ------------------------------------------------------

    with col1:

        st.markdown(
            """
            ### 🔌
            ## Transformer

            **High Current Source**

            Virtual

            Status: 🟢 READY
            """
        )


    # ------------------------------------------------------
    # R BANK
    # ------------------------------------------------------

    with col2:

        st.markdown(
            """
            ### 🟦
            ## R Bank

            **Resistance**

            Automatic switching

            Status: 🟢 READY
            """
        )


    # ------------------------------------------------------
    # XL BANK
    # ------------------------------------------------------

    with col3:

        st.markdown(
            """
            ### 🟨
            ## XL Bank

            **Inductive**

            Power factor control

            Status: 🟢 READY
            """
        )


    # ------------------------------------------------------
    # CONTACTOR
    # ------------------------------------------------------

    with col4:

        if test_active:

            contactor_status = "🔴 ON"

        else:

            contactor_status = "⚪ OFF"


        st.markdown(
            f"""
            ### ⚡
            ## Contactor K1

            **3-Pole Contactor**

            Status:

            # {contactor_status}
            """
        )


    # ------------------------------------------------------
    # MCB
    # ------------------------------------------------------

    with col5:

        if test_active:

            mcb_status = "🔴 TESTING"

        else:

            mcb_status = "🟢 READY"


        st.markdown(
            f"""
            ### 🔲
            ## MCB

            **{rating} A**

            Type: **{mcb_type}**

            {mcb_status}
            """
        )


    st.divider()


    # ======================================================
    # CONNECTION FLOW
    # ======================================================

    st.markdown(
        "### 🔗 Virtual Power Flow"
    )


    flow1, flow2, flow3, flow4, flow5 = st.columns(5)


    with flow1:

        st.info(
            "SOURCE\n\n⚡"
        )


    with flow2:

        st.info(
            "R BANK\n\nΩ"
        )


    with flow3:

        st.info(
            "XL BANK\n\nL"
        )


    with flow4:

        if test_active:

            st.error(
                "CONTACTOR K1\n\n⚡ ON"
            )

        else:

            st.warning(
                "CONTACTOR K1\n\nOFF"
            )


    with flow5:

        if test_active:

            st.error(
                f"MCB\n\n{rating}A"
            )

        else:

            st.success(
                f"MCB\n\n{rating}A"
            )


    st.divider()


    # ======================================================
    # SAFETY SYSTEM
    # ======================================================

    st.markdown(
        "### 🛡 Safety System"
    )


    safety1, safety2, safety3, safety4 = st.columns(4)


    with safety1:

        st.success(
            "✓ Door Interlock"
        )


    with safety2:

        st.success(
            "✓ Emergency Stop"
        )


    with safety3:

        st.success(
            "✓ Arc Chute"
        )


    with safety4:

        st.success(
            "✓ Overcurrent Protection"
        )


    st.divider()


    # ======================================================
    # CONTROL SYSTEM
    # ======================================================

    st.markdown(
        "### 🖥 Control & Data Acquisition"
    )


    c1, c2, c3 = st.columns(3)


    with c1:

        st.info(
            """
            **PLC / Industrial PC**

            Test sequencing

            Contactor control

            Safety interlocks
            """
        )


    with c2:

        st.info(
            """
            **Data Acquisition**

            Current

            Voltage

            Trip time

            I²t
            """
        )


    with c3:

        st.info(
            """
            **HMI**

            Parameter input

            Live waveform

            AI diagnosis

            Report generation
            """
        )


    st.divider()


    # ======================================================
    # CURRENT SCENARIO
    # ======================================================

    st.markdown(
        "### 🔥 Current Test Scenario"
    )


    scenario_description = {

        "NORMAL":
            "Normal MCB operating condition",

        "HIGH CURRENT":
            "High fault-current simulation",

        "SLOW TRIP":
            "Delayed MCB trip simulation",

        "ABNORMAL":
            "Abnormal test condition simulation"

    }


    st.warning(
        f"Scenario: **{scenario}**\n\n"
        f"{scenario_description.get(scenario, '')}"
    )
# @copyright Copyright 2023 United States Government as represented by the Administrator of the
#            National Aeronautics and Space Administration.  All Rights Reserved. */
#
# For security purposes, variable server is disabled by default. These two lines, enable variable server.
trick.var_allow_connections()
trick.var_resolve_hostname()

# Remaining trick setup.
trick.sim_services.exec_set_trap_sigfpe(1)
simControlPanel = trick.SimControlPanel()
trick.add_external_application(simControlPanel)
trickView = trick.TrickView()
trick.add_external_application(trickView)
trickView.set_auto_open_file('trick_tvs/Phase1_PartA_GenericEclssPcsFluid.tv')
trick.real_time_enable()
trick.sim_services.exec_set_terminate_time(86400)
trick.exec_set_software_frame(0.0125)
trick.TMM_reduced_checkpoint(False)
trick_mm.mm.set_expanded_arrays(True)
trick_sys.sched.set_enable_freeze(True)
trick_sys.sched.set_freeze_command(True)
trick.var_server_set_port(10000) # Set Variable server port

################################################################################
# GUNNS config and input settings
################################################################################
# Pending...
proc skyegg_tie_off_unconnected_op_pins {} {
    set gnd [get_nets -quiet {<const0>}]
    set vcc [get_nets -quiet {<const1>}]
    foreach pin [get_pins -quiet -hierarchical -filter {NAME =~ *s_axis_operation_tvalid && DIRECTION == IN}] {
        if {[llength [get_nets -quiet -of_objects $pin]] == 0} {
            if {[llength $vcc] == 0} {
                create_cell -reference VCC pnr_vcc
                create_net pnr_vcc_n
                connect_net -net pnr_vcc_n -objects [get_pins pnr_vcc/P]
                set vcc [get_nets pnr_vcc_n]
            }
            connect_net -hierarchical -net $vcc -objects $pin
        }
    }
    foreach pin [get_pins -quiet -hierarchical -filter {NAME =~ *s_axis_operation_tdata* && DIRECTION == IN}] {
        if {[llength [get_nets -quiet -of_objects $pin]] == 0} {
            if {[llength $gnd] == 0} {
                create_cell -reference GND pnr_gnd
                create_net pnr_gnd_n
                connect_net -net pnr_gnd_n -objects [get_pins pnr_gnd/G]
                set gnd [get_nets pnr_gnd_n]
            }
            connect_net -hierarchical -net $gnd -objects $pin
        }
    }
}

proc skyegg_run_pnr {} {
    skyegg_tie_off_unconnected_op_pins
    opt_design
    place_design
    route_design
}

proc skyegg_get_port_objs {port_name} {
    set objs [get_ports -quiet "${port_name}\[*]"]
    if {[llength $objs] == 0} {
        set objs [get_ports -quiet $port_name]
    }
    return $objs
}

proc skyegg_max_datapath_delay {paths} {
    set best ""
    foreach p $paths {
        set d [get_property -quiet DATAPATH_DELAY $p]
        if {$d ne "" && ($best eq "" || $d > $best)} {
            set best $d
        }
    }
    if {$best eq ""} {
        return ""
    }
    return [format "%.3f" $best]
}

proc skyegg_extract_timing {out_file out_port in_ports {has_clock 1} {npaths 100}} {
    set regs [expr {$has_clock ? [all_registers] : [list]}]
    set has_regs [expr {$has_clock && [llength $regs] > 0}]
    set out_objs [skyegg_get_port_objs $out_port]
    set metrics [dict create]

    set out_delay ""
    if {$has_regs && [llength $out_objs] > 0} {
        set paths [get_timing_paths -quiet -from $regs -to $out_objs -max_paths $npaths -delay_type max -sort_by slack]
        set out_delay [skyegg_max_datapath_delay $paths]
    }
    dict set metrics output_timing $out_delay

    set min_cycle ""
    if {$has_regs} {
        set paths [get_timing_paths -quiet -from $regs -to $regs -max_paths $npaths -delay_type max -sort_by slack]
        set min_cycle [skyegg_max_datapath_delay $paths]
    }
    dict set metrics min_cycle_timing $min_cycle

    foreach pair $in_ports {
        set label [lindex $pair 0]
        set pname [lindex $pair 1]
        set in_objs [skyegg_get_port_objs $pname]

        set in_delay ""
        if {$has_regs && [llength $in_objs] > 0} {
            set paths [get_timing_paths -quiet -from $in_objs -to $regs -max_paths $npaths -delay_type max -sort_by slack]
            set in_delay [skyegg_max_datapath_delay $paths]
        }
        dict set metrics "input_timing_${label}" $in_delay

        set dir_delay ""
        if {!$has_regs && [llength $in_objs] > 0 && [llength $out_objs] > 0} {
            set paths [get_timing_paths -quiet -from $in_objs -to $out_objs -max_paths $npaths -delay_type max -sort_by slack]
            set dir_delay [skyegg_max_datapath_delay $paths]
        }
        dict set metrics "direct_path_${label}_to_P" $dir_delay
    }

    file mkdir [file dirname $out_file]
    set fp [open $out_file w]
    dict for {k v} $metrics {
        puts $fp "${k}=${v}"
    }
    close $fp
}

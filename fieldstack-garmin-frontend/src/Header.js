
// My header js file. ( component )

import React from 'react';
import { Link } from 'react-router-dom';


function Header(){

    return (

        <header>

            <h1> My Garmin stats </h1>
            <nav>
                <ul>
                    <li><Link to="/Home"> HOME </Link></li>
                    <li><Link to="/"> LETS SEE SOME STATS</Link></li>
                    <li><Link to="/MqttData"> SENSOR DATA </Link></li>
                    <li><Link to="/latest-telemetry"> NODES </Link></li>
                    <li><Link to="/telemetry-map"> NODE_MAP </Link></li>
                    <li><Link to="/goals"> GOALS </Link></li>
                    <li><Link to="/device-status"> DEVICES </Link></li>
                    
                    <li><a href ="#"> ABOUT </a></li>

                </ul>
            </nav>

            <hr></hr>


        </header>

      );
 }

export default Header
